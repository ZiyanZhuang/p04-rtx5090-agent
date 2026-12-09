"""Read the course's actual task, generate code offline, and validate on the Task device."""

import argparse
import ast
from hashlib import sha256
import json
from math import log2
import os
from pathlib import Path
import re
from shlex import join
import shutil
from statistics import mean, median
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

from course_tools import inventory
from llama_model import LlamaModel, messages_for


ROOT = Path(__file__).resolve().parent
PUBLIC_P04_TASK = '39fd3f765fc474e1a78213ebfd1d51ca5150ed93d28861203e6385bdca5ff512'
PUBLIC_P04_FILES = {
    'README.md': 'ade5b827fbd40071c95b1928dea59f17d3fd180b6ff3446012d32017ccabcf72',
    'cases.json': '0c5382046b2d4eb9b0c8739bd22715c05e9d1b0d1b97469e568b28cdb3bf315d',
    'check.py': 'f69f9feba1cd7ae343b328dd51818b330df9c4f0745b2b7d9f98c07669ddde44',
    'contract.json': '768e40e6da1b8e7a11b46e9232da45f13c614d87bc824d960f0065f47ae4d858',
    'reference.py': '605f7461892d3b67081f91685ae2fd48095f61b33a23ca5bbcfc6676f7f28b4e',
    'submission.py': '892435f97514d1168e8dd12aa16a43a8af1ed91ab768414179250ab29607e6e0',
}
IMPORTS = {'torch', 'triton', 'math', 'functools', 'typing', 'operator', 'itertools', 'collections',
           'numpy', 'threading'}
BLOCKED = {'open', 'eval', 'exec', 'compile', 'input', 'getattr', 'setattr', 'vars', 'dir',
           'locals', 'globals', 'load', 'save', 'hub', 'cpp_extension', 'from_file', 'ctypes'}


def read_json(path):
    return json.loads(path.read_bytes())


def write_json(path, value):
    staged = path.with_suffix('.tmp')
    staged.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    staged.replace(path)


def task_exec(arguments, log, work):
    cache = work / 'cache'
    cache.mkdir(exist_ok=True)
    command = ['env', f'TRITON_CACHE_DIR={cache / "triton"}', f'CUDA_CACHE_PATH={cache / "cuda"}', *arguments]
    with log.open('wb') as stream:
        subprocess.run([sys.executable, os.environ['COURSE_TASK_EXEC'], join(map(str, command))],
                       stdout=stream, stderr=subprocess.STDOUT, check=True, timeout=540)


def dataset_context(manifest, work, output):
    reports, checkers = [], []
    remaining = 70_000
    for number, item in enumerate(manifest['datasets']):
        location = item['location']
        if location not in ('agent', 'task'):
            raise ValueError(f'Unknown dataset location: {location}')
        path = Path(item['path'])
        if not path.is_absolute():
            path = Path(manifest['base_dirs'][location]) / path
        report = {'name': item['name'], 'path': str(path), 'location': location}
        try:
            if location == 'agent':
                seen = inventory(path)
            else:
                result = work / f'dataset-{number}.json'
                task_exec(['python3', ROOT / 'course_tools.py', 'inventory', path, result],
                          output / f'dataset-{number}.log', work)
                seen = read_json(result)
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            reports.append(dict(report, error=str(error)))
            continue
        docs = seen['documents']
        files = {name.replace('\\', '/') for name in seen['files']}
        for file, code in docs.items():
            check = Path(file)
            cases = check.with_name('cases.json')
            if check.name == 'check.py' and cases.as_posix() in files:
                if all(flag in code for flag in ('--cases', '--submission', '--device', '--output', '--benchmark')):
                    checkers.append((item['name'], path / check, path / cases))
        excerpts = {}
        for name, content in docs.items():
            if remaining <= 0:
                break
            excerpts[name] = content[:remaining]
            remaining -= len(excerpts[name])
        reports.append(dict(report, files=seen['files'], documents=excerpts))
    return reports, checkers


def format_inputs(inputs):
    sections, references = [], []
    for item in inputs:
        sections.append(json.dumps({k: v for k, v in item.items() if k != 'documents'}, ensure_ascii=False))
        for name, text in item.get('documents', {}).items():
            text = text.replace('\r\n', '\n')
            document = f'### {item["name"]}/{name}\n{text}'
            if name.replace('\\', '/').split('/')[-1] == 'reference.py':
                references.append(document)
            else:
                sections.append(document)
    return '\n\n'.join(sections), '\n\n'.join(references)


def standard_p04_contract(task, inputs):
    """Select transport specialization only for the published task and package."""
    if sha256(task).hexdigest() != PUBLIC_P04_TASK or len(inputs) != 1:
        return False
    item = inputs[0]
    return set(item.get('files', ())) == PUBLIC_P04_FILES.keys() and {
        name: sha256(body.encode('utf-8')).hexdigest() for name, body in item.get('documents', {}).items()
    } == PUBLIC_P04_FILES


def declared_exports(task, inputs):
    """Read entry points explicitly declared in the task or a structured contract."""
    text = task.decode('utf-8-sig')
    directive = r'(?:\b(?:implement|export|required function|extra function|entry point)\b|实现|导出)'
    pattern = directive + r'\s+(?:the\s+(?:function\s+)?)?(?:`([a-z_][\w]*)(?=[(`])|([a-z_][\w]*)\s*\()'
    exports = {a or b for a, b in re.findall(pattern, text, re.IGNORECASE)}
    for item in inputs:
        for name, body in item.get('documents', {}).items():
            if Path(name).name != 'contract.json':
                continue
            try:
                contract = json.loads(body)
            except ValueError:
                continue
            if isinstance(contract, dict):
                for field in ('required_exports', 'required_functions', 'entry_points'):
                    values = contract.get(field)
                    if isinstance(values, list):
                        exports.update(x for x in values if isinstance(x, str) and x.isidentifier())
    return exports


def declared_reference(inputs, required):
    """Resolve a Task-side reference explicitly declared for the full contract."""
    references = set()
    if not required:
        return None
    for item in inputs:
        if item['location'] != 'task':
            continue
        docs = item.get('documents', {})
        for name, text in docs.items():
            if Path(name).name != 'contract.json':
                continue
            try:
                contract = json.loads(text)
                reference = contract.get('reference') if isinstance(contract, dict) else None
                if not isinstance(reference, str):
                    continue
                file = Path(reference)
                if file.is_absolute() or '..' in file.parts or file.suffix != '.py':
                    continue
                relative = Path(name).parent / file
                tree = ast.parse(docs[relative.as_posix()])
            except (KeyError, SyntaxError, ValueError):
                continue
            exports = {node.name for node in tree.body if isinstance(node, ast.FunctionDef)}
            if required <= exports:
                references.add(Path(item['path']) / relative)
    return next(iter(references)) if len(references) == 1 else None


class CodeModel:
    def __init__(self, model_path):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self.device = os.environ.get('P04_AGENT_MODEL_DEVICE', 'cuda:0')
        self.tokens = int(os.environ.get('P04_AGENT_MAX_TOKENS', '2700'))
        self.model_identity = {'config_sha256': sha256((model_path / 'config.json').read_bytes()).hexdigest()}
        if (model_path / 'model-receipt.json').is_file():
            self.model_identity['snapshot_receipt_sha256'] = sha256(
                (model_path / 'model-receipt.json').read_bytes()).hexdigest()
        torch.set_num_threads(4)
        self.torch = torch
        self.tokenizer = AutoTokenizer.from_pretrained(model_path, local_files_only=True, trust_remote_code=False)
        self.model = AutoModelForCausalLM.from_pretrained(
            model_path, local_files_only=True, trust_remote_code=False,
            dtype=torch.float32 if self.device == 'cpu' else torch.bfloat16,
        ).to(self.device).eval()

    def generate(self, instruction, context):
        prompt = self.tokenizer.apply_chat_template(messages_for(instruction, context), tokenize=False,
                                                    add_generation_prompt=True)
        batch = self.tokenizer(prompt, return_tensors='pt', add_special_tokens=False).to(self.device)
        prompt_tokens = batch.input_ids.shape[1]
        if prompt_tokens + self.tokens > self.model.config.max_position_embeddings:
            raise ValueError('The full task and supplied context exceed the model context window')
        with self.torch.inference_mode():
            completion = self.model.generate(**batch, do_sample=False, temperature=None, top_p=None, top_k=None,
                                             max_new_tokens=self.tokens)
        return self.tokenizer.decode(completion[0, prompt_tokens:], skip_special_tokens=True)


def save_module(text, path, entry=None, *, probe=False):
    block = re.search(r'```(?:python|py)?[^\S\n]*\n(.*?)```', text, re.DOTALL)
    source = (block[1] if block else text).strip() + '\n'
    tree = ast.parse(source, filename=str(path))
    exports = {node.name for node in tree.body if isinstance(node, ast.FunctionDef)}
    if (entry and entry not in exports) or not any(not name.startswith('_') for name in exports):
        raise ValueError(f'Generated code has no required entry point {entry or "(task exports)"}')
    triton_language = set()
    allowed_imports = IMPORTS | {'copy'} if probe else IMPORTS
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == 'triton.language':
                    triton_language.add(alias.asname or 'triton.language')
                elif alias.name == 'triton':
                    triton_language.add((alias.asname or 'triton') + '.language')
        elif isinstance(node, ast.ImportFrom) and node.module == 'triton':
            triton_language.update(alias.asname or alias.name for alias in node.names if alias.name == 'language')
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            modules = [alias.name for alias in node.names] if isinstance(node, ast.Import) else [node.module or '']
            if (any(module.split('.')[0] not in allowed_imports or 'cpp_extension' in module for module in modules)
                    or any(alias.name in BLOCKED or alias.name == '*' for alias in node.names)):
                raise ValueError(f'Generated module requested unsupported imports: {modules}')
        if isinstance(node, ast.Attribute) and (node.attr in BLOCKED or node.attr.startswith('__')):
            if node.attr != 'load' or ast.unparse(node.value) not in triton_language:
                raise ValueError(f'Generated module requested an unsupported attribute: {ast.unparse(node)}')
        if isinstance(node, ast.Name) and node.id in BLOCKED:
            raise ValueError(f'Generated module requested an unsupported operation: {node.id}')
    path.write_text(source, encoding='utf-8')
    return {'sha256': sha256(source.encode('utf-8')).hexdigest(), 'exports': sorted(exports)}


def repair_placement(task, result, candidate, destination):
    if not all(term in task for term in (b'run_pipeline', b'inputs_cpu', b'params_device')):
        return None
    source = candidate.read_text(encoding='utf-8')
    compatible = any(
        isinstance(node, ast.FunctionDef) and node.name == 'run_pipeline'
        and len(node.args.posonlyargs + node.args.args) == 3
        for node in ast.parse(source).body
    )
    if not compatible:
        return None
    errors = [test.get('error', '').lower() for suite in result['course'] for test in suite['correctness']]
    wrong_device = any('cuda' in error and 'cpu' in error and
                       ('same device' in error or 'input type' in error) for error in errors)
    if not wrong_device:
        return None
    source += '''

import torch

_p04_before_placement_repair = run_pipeline


def run_pipeline(workload, inputs_cpu, params_device):
    task_device = next(value.device for value in params_device.values() if isinstance(value, torch.Tensor))
    return _p04_before_placement_repair(workload, inputs_cpu.to(device=task_device), params_device)
'''
    return dict(save_module(source, destination, 'run_pipeline'), repair='move host input to parameter device')


def evaluate(code, probe, checkers, work, output, attempt):
    report = {'probe': [], 'course': [], 'errors': []}
    device = os.environ.get('P04_TASK_DEVICE', 'cuda:0')
    tests = []
    if probe:
        path = output / f'attempt-{attempt}-contract.json'
        tests.append((None, ['python3', ROOT / 'course_tools.py', 'probe', probe, code, path, device], path))
    for index, (name, checker, cases) in enumerate(checkers):
        path = output / f'attempt-{attempt}-course-{index + 1}.json'
        tests.append((name, ['python3', checker, '--cases', cases, '--submission', code,
                             '--device', device, '--benchmark', '--output', path], path))
    for name, command, path in tests:
        log = path.with_suffix('.log')
        try:
            task_exec(command, log, work)
            rows = read_json(path)
            if name is None:
                report['probe'] = rows
            else:
                correctness, performance = rows['correctness'], rows['performance']
                gains = [max(0., min(1., log2(row['baseline_median'] / row['candidate_median'])))
                         if row['correct'] else 0. for row in performance]
                report['course'].append({
                    'dataset': name, 'finished': bool(rows['finished']), 'correctness': correctness,
                    'performance_correct': [row['correct'] for row in performance], 'gains': gains,
                    'benchmark': performance,
                })
        except (OSError, ValueError, KeyError, ArithmeticError, subprocess.SubprocessError) as error:
            tail = log.read_bytes()[-1500:].decode('utf-8', errors='replace') if log.is_file() else ''
            report['errors'].append({'dataset': name, 'error': str(error), 'log_tail': tail})
    return report


def calibrate_probe(probe, reference, work, output):
    result = output / 'contract-probe-reference.json'
    log = result.with_suffix('.log')
    device = os.environ.get('P04_TASK_DEVICE', 'cuda:0')
    try:
        task_exec(['python3', ROOT / 'course_tools.py', 'probe', probe,
                   reference, result, device], log, work)
        rows = read_json(result)
        return {'valid': bool(rows) and all(row['passed'] for row in rows), 'rows': rows}
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        tail = log.read_bytes()[-1100:].decode('utf-8', errors='replace') if log.is_file() else ''
        return {'valid': False, 'error': str(error), 'log_tail': tail}


def rank(result, probe, checkers):
    variants = result['probe']
    suites = result['course']
    finished = all(row['finished'] and row['correctness'] for row in suites)
    correctness = [test['passed'] for suite in suites for test in suite['correctness']]
    correctness.extend(passed for suite in suites for passed in suite['performance_correct'])
    variant_count = sum(row['passed'] for row in variants)
    complete = bool((probe or checkers) and finished and len(suites) == len(checkers)
                    and all(correctness) and (not probe or (variants and variant_count == len(variants)))
                    and not result['errors'] and not result.get('missing_exports'))
    gains = [gain for suite in suites for gain in suite['gains']]
    return complete, sum(passed is True for passed in correctness), variant_count, sum(gains)


def round_speedups(case):
    if not case.get('correct'):
        return ()
    baseline, candidate = case.get('baseline_seconds', []), case.get('candidate_seconds', [])
    if not baseline or len(candidate) != len(baseline) or min(baseline + candidate) <= 0:
        return ()
    return tuple(before / after for before, after in zip(baseline, candidate))


def benchmark_quality(result, probe, checkers):
    correctness = rank(result, probe, checkers)
    rows = [row for suite in result['course'] for row in suite['benchmark']]
    ratios = [round_speedups(row) for row in rows]
    strict = sum(bool(ratio) and min(ratio) > 2.0 for ratio in ratios)
    worst = min((min(ratio, default=0.) for ratio in ratios), default=0.)
    mean = sum(sum(ratio) / len(ratio) if ratio else 0. for ratio in ratios) / max(1, len(ratios))
    return correctness[:3] + (strict, worst, mean)


def family_winners(scored):
    families = ('matrix', 'conv', 'norm')
    winners = {}
    for family in families:
        choices = []
        for code, result, quality in scored:
            cases = [case for suite in result['course'] for case in suite['correctness']
                     if case['id'].startswith(f'public-{family}-')]
            timers = [row for suite in result['course'] for row in suite['benchmark']
                      if row['id'].startswith(f'public-{family}-')]
            resources = [row for row in result.get('development', {}).get('resources', [])
                         if row['family'] == family]
            if cases and all(row['passed'] for row in cases) and timers and all(row['passed'] for row in resources):
                ratios = [round_speedups(row) for row in timers]
                development = [row for row in result.get('development', {}).get('timings', [])
                               if row['workload']['family'] == family]
                if all(ratios) and all(round_speedups(row) for row in development):
                    public_floor = min(map(median, ratios))
                    gains = timing_gains(development)
                    choices.append(((min(2.10, public_floor), mean(gains) if gains else 0.,
                                     min(map(min, ratios))), quality, code))
        if choices:
            winners[family] = max(choices, key=lambda choice: choice[:2])[2]
    return winners


def copy_pipeline(code, folder):
    folder.mkdir()
    shutil.copyfile(code, folder / 'submission.py')
    dense = code.with_name('dense.py')
    if dense.is_file():
        shutil.copyfile(dense, folder / 'dense.py')
    original = code.parent / 'original' / 'submission.py'
    if original.is_file():
        copy_pipeline(original, folder / 'original')


def compose(base, winners, folder):
    modules = list(dict.fromkeys([base, *winners.values()]))
    names = {code: f'component_{i}' for i, code in enumerate(modules)}
    for code, name in names.items():
        copy_pipeline(code, folder / name)
    selected = {family: names[code] for family, code in winners.items()}
    code = '''import importlib.util
import sys
from pathlib import Path


def _load(name):
    path = Path(__file__).parent / name / 'submission.py'
    spec = importlib.util.spec_from_file_location('p04_runtime_' + str(abs(hash(path))), path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


_baseline = _load('component_0')
_entries = {family: _load(name).run_pipeline for family, name in ROUTES.items()}


def __getattr__(name):
    return getattr(_baseline, name)


def run_pipeline(workload, inputs_cpu, params_device):
    runner = _entries.get(workload.get('family'), _baseline.run_pipeline)
    return runner(workload, inputs_cpu, params_device)
'''
    path = folder / 'submission.py'
    path.write_text(f'ROUTES = {selected!r}\n' + code, encoding='utf-8')
    return path


def development_check(code, result, package, work, output, label):
    device = os.environ.get('P04_TASK_DEVICE', 'cuda:0')
    path = output / f'attempt-{label}-development.json'
    log = path.with_suffix('.log')
    try:
        task_exec(['python3', ROOT / 'course_tools.py', 'development', package, code, path, device], log, work)
        result['development'] = read_json(path)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        tail = log.read_bytes()[-1500:].decode('utf-8', errors='replace') if log.is_file() else ''
        result['development'] = {'error': str(error), 'log_tail': tail}


def timing_gains(rows):
    return [max(0., min(1., log2(median(row['baseline_seconds']) / median(row['candidate_seconds']))))
            if round_speedups(row) else 0. for row in rows]


def optimization_quality(result, probe, checkers, require_development):
    public = benchmark_quality(result, probe, checkers)
    development = result.get('development', {})
    resource_count = sum(row['passed'] for row in development.get('resources', []))
    timings = development.get('timings', [])
    family_gains = [timing_gains([row for row in timings if row['workload']['family'] == family])
                    for family in ('matrix', 'conv', 'norm')]
    development_gain = mean(mean(gains) if gains else 0. for gains in family_gains)
    medians = [median(ratio) if ratio else 0. for suite in result['course']
               for row in suite['benchmark'] for ratio in [round_speedups(row)]]
    public_floor = min(medians, default=0.)
    return (*public[:3], not require_development or resource_count == 3, resource_count,
            sum(value > 2. for value in medians), min(2.10, public_floor), development_gain,
            public[4], public[5])


DENSE_TRANSPORT = '''import importlib.util
from math import prod
import sys
from threading import Lock
from pathlib import Path

import torch


def _load(path):
    name = 'p04_' + path.stem + '_' + str(abs(hash(path)))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


_root = Path(__file__).parent
_original_path = _root / 'original' / 'submission.py'
_original = _load(_original_path) if _original_path.is_file() else None
_compute = _load(_root / 'dense.py').compute_device
_overlap_enabled = False
_transport = 'staged'
_transfer_lock = Lock()
_scratch = None
_overlap = {}


def _make_scratch():
    return (torch.empty(8 * 1024**2, dtype=torch.bfloat16, device='cpu', pin_memory=True),
            torch.empty(8 * 1024**2, dtype=torch.bfloat16, device='cpu', pin_memory=True))


def __getattr__(name):
    if _original is None:
        raise AttributeError(name)
    return getattr(_original, name)


def run_pipeline(workload, inputs_cpu, params_device):
    family = workload.get('family')
    if _original is not None and (family not in ('matrix', 'norm') or 'weight' not in params_device):
        return _original.run_pipeline(workload, inputs_cpu, params_device)
    weight = params_device['weight']
    if _original is not None and weight.device.type != 'cuda':
        return _original.run_pipeline(workload, inputs_cpu, params_device)
    if weight.device.type != 'cuda':
        return _compute(workload, inputs_cpu, params_device)
    if inputs_cpu.dtype != torch.bfloat16 or (
        family == 'conv' and inputs_cpu.numel() * inputs_cpu.element_size() < 192 * 1024
    ):
        return _compute(workload, inputs_cpu.to(weight.device, non_blocking=True), params_device).cpu()
    stream = torch.cuda.current_stream(weight.device)
    size = inputs_cpu.numel() * inputs_cpu.element_size()
    if _transport == 'pageable' and size <= 8 * 1024**2:
        with torch.cuda.device(weight.device):
            return _compute(workload, inputs_cpu.to(weight.device, non_blocking=True), params_device).cpu()
    with _transfer_lock:
        if _overlap_enabled and family == 'norm' and 2 * 1024**2 <= size <= 30 * 1024**2:
            return _overlapped_norm(workload, inputs_cpu, params_device, weight.device, stream)
        try:
            return _pinned_pipeline(workload, inputs_cpu, params_device, weight.device, stream)
        except Exception:
            stream.synchronize()
            raise


def _overlapped_norm(workload, inputs_cpu, params_device, device, parent):
    global _scratch
    if _scratch is None:
        _scratch = _make_scratch()
    if device not in _overlap:
        _overlap[device] = ((torch.cuda.Stream(device=device), _scratch),
                            (torch.cuda.Stream(device=device), _make_scratch()))
    workers = _overlap[device]
    rows, width = inputs_cpu.shape
    midpoint = (rows + 1) // 2
    output = torch.empty_like(inputs_cpu)
    queued = []
    try:
        for (stream, (tx, rx)), (start, stop) in zip(workers, ((0, midpoint), (midpoint, rows))):
            length = stop - start
            tx = tx[:length * width].view(length, width)
            rx = rx[:length * width].view(length, width)
            tx.copy_(inputs_cpu[start:stop])
            stream.wait_stream(parent)
            with torch.cuda.stream(stream):
                gpu_input = tx.to(device, non_blocking=True)
                gpu_output = _compute(dict(workload, M=length), gpu_input, params_device)
                rx.copy_(gpu_output, non_blocking=True)
            queued.append((stream, start, stop, rx, gpu_input, gpu_output))
        for stream, start, stop, rx, _, _ in queued:
            stream.synchronize()
            output[start:stop].copy_(rx)
        return output
    except Exception:
        for stream, _ in workers:
            stream.synchronize()
        raise


def _pinned_pipeline(workload, inputs_cpu, params_device, device, stream):
    global _scratch
    family = workload['family']
    rows = len(inputs_cpu)
    input_shape = tuple(inputs_cpu.shape[1:])
    output_shape = input_shape
    if family == 'matrix':
        output_shape = (workload['N'],)
    elif family == 'conv':
        output_shape = (workload['Cout'], *input_shape[1:])
    input_width, output_width = prod(input_shape), prod(output_shape)
    scratch = (16 * 1024**2) // inputs_cpu.element_size()
    block = min(rows, scratch // max(input_width, output_width))
    if _scratch is None:
        _scratch = _make_scratch()
    tx, rx = _scratch
    tx = tx[:block * input_width].view(block, *input_shape)
    rx = rx[:block * output_width].view(block, *output_shape)
    if block == rows:
        tx.copy_(inputs_cpu)
        result = _compute(workload, tx.to(device, non_blocking=True), params_device)
        if _transport == 'pageable-output':
            return result.cpu()
        rx.copy_(result, non_blocking=True)
        stream.synchronize()
        return rx.clone()

    output = torch.empty((rows, *output_shape), dtype=inputs_cpu.dtype, device='cpu')
    size_key = 'B' if family == 'conv' else 'M'
    for start in range(0, rows, block):
        stop = min(rows, start + block)
        size = stop - start
        tx[:size].copy_(inputs_cpu[start:stop])
        device_input = tx[:size].to(device, non_blocking=True)
        result = _compute({**workload, size_key: size}, device_input, params_device)
        rx[:size].copy_(result, non_blocking=True)
        stream.synchronize()
        output[start:stop].copy_(rx[:size])
    return output
'''


def transport_candidate(model, context, folder, original=None, repair=''):
    folder.mkdir()
    families = 'only the matrix and norm' if original else 'the matrix, convolution, and norm'
    request = (
        f'From the actual task and supplied references, implement {families} arithmetic '
        'as a self-contained module with compute_device(workload, inputs_device, params_device). '
        'The caller handles all transfers, row chunking and output allocation on CPU. Receive CUDA BF16 '
        'input and CUDA parameters and return a new BF16 tensor on the same CUDA device. '
        'Use standard Triton, import triton.language as tl, with masked tails and live weights. '
        'For matrix use tl.dot with FP32 accumulation, exact libdevice.erf GELU and affine bias in FP32. '
        'For norm use several rows per Triton program, centered FP32 variance and fused affine, '
        'SiLU and multiplication by original input. For convolution, if required, use '
        'BF16 cuDNN with the live bias and then in-place ReLU. No host transfers, extra synchronization, '
        'memoization, or fallback to another implementation. Return just the complete Python module.' + repair
    )
    generated = save_module(model.generate(request, context), folder / 'dense.py', 'compute_device')
    if original:
        copy_pipeline(original, folder / 'original')
    entry = folder / 'submission.py'
    entry.write_text(DENSE_TRANSPORT, encoding='utf-8')
    return entry, generated


def focus_candidate(model, context, folder, base, family, repair=''):
    folder.mkdir()
    recipes = {
        'matrix': ('medium matrix with a moderate output width',
                   "family != 'matrix' or workload.get('N', 0) > 512 "
                   "or inputs_cpu.numel() * inputs_cpu.element_size() > 8 * 1024 * 1024",
                   'Multiply the [M,K] input tile and [K,N] live weight tile with tl.dot and '
                   'a FP32 accumulator. Coalesce writes over N and fuse bias and exact erf GELU. '
                   'Use independent row, reduction, and column masks. Tune tile width for occupancy '
                   'and keep the K loop short. '),
        'conv': ('narrow single-image convolution',
                 "family != 'conv' or workload.get('B') != 1 or workload.get('Cout', 0) > 32 "
                 "or inputs_cpu.numel() * inputs_cpu.element_size() > 1024 * 1024",
                 'Implement 1x1 and 3x3 as implicit GEMM using Triton tl.dot. Use rows for output '
                 'channels, columns for contiguous output pixels and reduction over input channels '
                 'and filter offsets. Every weight offset and mask must be [BLOCK_OUT, BLOCK_K]. '
                 'Every input patch offset and padding mask must be [BLOCK_K, BLOCK_PIXELS]: '
                 'the channel and filter offsets vary along rows and spatial output pixels vary along columns. '
                 'Then tl.dot(W, X) and the accumulator have shape [BLOCK_OUT, BLOCK_PIXELS]. '
                 'Use BF16 multiplicands, FP32 accumulation, and fuse FP32 bias plus ReLU. '
                 'Use the same kernel with a single filter offset for 1x1. Include odd pixel tile tails. '),
        'norm': ('small affine gated layer normalization',
                 "family != 'norm' or inputs_cpu.numel() * inputs_cpu.element_size() > 2 * 1024 * 1024",
                 'Use one fused Triton kernel. Favor a lightweight warp configuration and '
                 'one or two rows per program for short widths. Compute mean and centered variance in FP32 with '
                 'the actual width, apply the live FP32 affine scale and bias, then SiLU and the '
                 'original input. Mask row and width tails. '),
    }
    purpose, fallback, recipe = recipes[family]
    request = (
        f'Implement only {purpose} from the actual task. Other operations are provided by the caller. '
        'Export compute_device(workload, inputs_device, params_device). Receive BF16 CUDA input and '
        'placed parameters and return a new BF16 CUDA tensor in the documented layout. '
        + recipe + 'Use import triton.language as tl and standard PyTorch. Do not copy to the CPU, '
        'read files, specialize to exact benchmark shapes, cache inputs or parameters, or synchronize. '
        'Return just the complete module and include all imports and helpers.' + repair
    )
    generated = save_module(model.generate(request, context), folder/'dense.py', 'compute_device')
    copy_pipeline(base, folder/'original')
    source = DENSE_TRANSPORT.replace("family not in ('matrix', 'norm')", f'({fallback})', 1)
    source = source.replace("_transport = 'staged'", "_transport = 'pageable'", 1)
    entry = folder/'submission.py'
    entry.write_text(source, encoding='utf-8')
    return entry, generated


def focused_failures(result, family):
    suites = [row for suite in result['course'] for row in suite['correctness'] + suite['benchmark']]
    failures = list(result['errors'])
    failures += [row for row in suites + result['probe'] if not row.get('passed', row.get('correct'))]
    failures += [row for row in result.get('development', {}).get('timings', [])
                 if row['workload']['family'] == family and not row['correct']]
    return [{'case': row.get('id', row.get('workload', row.get('dataset'))),
             'error': str(row.get('error', 'numerical mismatch'))[-480:]}
            for row in failures[:4]]


def bound_generated_transport(code, folder):
    source = code.read_text(encoding='utf-8')
    entries = [node.name for node in ast.parse(source).body
               if isinstance(node, ast.FunctionDef) and node.name in {'_compute_device', 'compute_device'}
               and len(node.args.posonlyargs + node.args.args) == 3]
    if len(entries) != 1:
        return None
    folder.mkdir()
    (folder / 'dense.py').write_text(source + f'\ncompute_device = {entries[0]}\n', encoding='utf-8')
    path = folder / 'submission.py'
    path.write_text(DENSE_TRANSPORT, encoding='utf-8')
    return path


def requests_pinned_memory(code):
    tree = ast.parse(code.read_bytes())
    return any((isinstance(node, ast.Attribute) and node.attr == 'pin_memory')
               or (isinstance(node, ast.keyword) and node.arg == 'pin_memory'
                   and not (isinstance(node.value, ast.Constant) and node.value.value is False))
               for node in ast.walk(tree))


def optimize(model, task_context, baseline, baseline_result, probe, checkers, work, output, receipt):
    target = sum(len(suite['benchmark']) for suite in baseline_result['course'])
    score = benchmark_quality(baseline_result, probe, checkers)
    if not target or not score[0]:
        return baseline, score[0]
    resource_tests = os.environ.get('P04_TASK_DEVICE', 'cuda:0').startswith('cuda')
    _, checker, _ = checkers[0]

    def trial_quality(code, result, label):
        if resource_tests:
            development_check(code, result, checker.parent, work, output, label)
        return optimization_quality(result, probe, checkers, resource_tests)

    recipes = (ROOT / 'performance.md').read_text(encoding='utf-8')
    receipt['performance_knowledge_sha256'] = sha256(recipes.encode()).hexdigest()
    context = task_context + '\n\nPERFORMANCE RECIPES:\n' + recipes
    scored = [(baseline, baseline_result, trial_quality(baseline, baseline_result, 'original'))]
    if resource_tests and baseline.with_name('dense.py').is_file():
        profiles = {
            'pageable': ("_transport = 'staged'", "_transport = 'pageable'"),
            'pageable-output': ("_transport = 'staged'", "_transport = 'pageable-output'"),
            'overlapped-transport': ('_overlap_enabled = False', '_overlap_enabled = True'),
        }
        for label, (before, after) in profiles.items():
            folder = work / label
            copy_pipeline(baseline, folder)
            path = folder / 'submission.py'
            source = path.read_text(encoding='utf-8')
            if before not in source:
                continue
            path.write_text(source.replace(before, after, 1), encoding='utf-8')
            result = evaluate(path, probe, checkers, work, output, label)
            quality = trial_quality(path, result, label)
            receipt['attempts'].append({'optimization': label, 'validation': result, 'rank': list(quality)})
            scored.append((path, result, quality))
    stages = (
        'Use the development measurements to improve matrix and small normalization. For matrix, '
        'coalesce output writes, specialize the K loop using tl.static_range when it fits, and choose '
        'tile width for occupancy on narrow outputs. Use exact FP32 GELU after accumulation. For small '
        'normalization, try two or four rows per CTA and one fused launch with centered FP32 variance. '
        'Keep safe bounded transfer buffers and the accepted convolution paths.',
        'Repair the slowest remaining numerical or performance paths. For narrow output convolution, '
        'direct pageable transport plus fused NCHW implicit GEMM can avoid intermediate conversion or '
        'launch overhead. For small 1x1 NCHW, avoid both im2col and a weight layout copy. Keep cuDNN '
        'for large shapes, and preserve all passing paths and the resource ceiling.',
    )
    generation_feedback = ''
    for index, focus in enumerate(stages, 1):
        current, measurement, _ = max(scored, key=lambda trial: trial[2])
        folder = work / f'optimization-{index}'
        folder.mkdir()
        path = folder / 'submission.py'
        record = {'optimization': index}
        receipt['attempts'].append(record)
        try:
            benchmarks = [row for suite in measurement['course'] for row in suite['benchmark']]
            program = current.read_text(encoding='utf-8')
            dense = current.with_name('dense.py')
            if dense.is_file():
                program += '\n\nGENERATED DEVICE COMPUTE MODULE:\n' + dense.read_text(encoding='utf-8')
            instruction = (IMPLEMENTATION_REQUEST + REFERENCE_REQUEST
                           + '\nImprove the validated program below, keeping all correct interfaces. '
                             'Target speedup greater than 2 in every repeated public and development round. '
                             'Expose CUDA arithmetic as _compute_device(workload, inputs_device, params_device) '
                             'so the runner can independently benchmark bounded host transport. '
                             'Use standard Triton. If needed, import triton.language as tl and spell pointer '
                             'access as tl.load / tl.store. Do not use alternate Triton dialects or file access. '
                           + focus + '\n\nPROGRAM:\n' + program
                           + '\n\nLATEST PUBLIC TIMINGS:\n' + json.dumps(benchmarks, ensure_ascii=False)
                           + '\n\nDEVELOPMENT MEASUREMENTS:\n'
                           + json.dumps(measurement.get('development', {}), ensure_ascii=False)
                           + generation_feedback)
            record['generated'] = save_module(model.generate(instruction, context), path, 'run_pipeline')
            generation_feedback = ''
            if resource_tests:
                bounded = bound_generated_transport(path, work / f'bounded-{index}')
                if bounded is None:
                    raise ValueError('Expose GPU arithmetic as _compute_device(workload, inputs_device, params_device)')
                path = bounded
                record['bounded_transport'] = True
            result = evaluate(path, probe, checkers, work, output, f'opt-{index}')
            failures = [row for suite in result['course'] for row in suite['correctness'] + suite['benchmark']
                        if row.get('passed', row.get('correct')) is False]
            if failures or result['errors']:
                generation_feedback = ('\nThe previous revision failed these tests. Use the diagnostics to repair it '
                                       'without losing interfaces from the passing program above:\n'
                                       + json.dumps((failures + result['errors'])[:3], ensure_ascii=False)[:2200])
            quality = trial_quality(path, result, f'opt-{index}')
            record.update(validation=result, rank=list(quality))
            scored.append((path, result, quality))
            if quality[0] and quality[3] and quality[5] == target and (not resource_tests or quality[7] >= .98):
                break
        except (ValueError, SyntaxError) as error:
            record['generation_error'] = str(error)
            generation_feedback = '\nThe preceding module was rejected. Fix this before returning code: ' + str(error)

    selected, _, best = max(scored, key=lambda trial: trial[2])
    if resource_tests and selected.with_name('dense.py').is_file() and selected != baseline:
        label = 'selected-pageable-output'
        folder = work/label
        copy_pipeline(selected, folder)
        path = folder/'submission.py'
        before = "_transport = 'staged'"
        source = path.read_text(encoding='utf-8')
        if before in source:
            path.write_text(source.replace(before, "_transport = 'pageable-output'", 1), encoding='utf-8')
            result = evaluate(path, probe, checkers, work, output, label)
            quality = trial_quality(path, result, label)
            receipt['attempts'].append({'optimization': label, 'validation': result, 'rank': list(quality)})
            scored.append((path, result, quality))
            if quality > best:
                selected, best = path, quality
    if resource_tests and best[7] < .98:
        for family in ('conv', 'norm', 'matrix'):
            repair = ''
            for suffix in ('', '-repair'):
                label = f'focused-{family}{suffix}'
                record = {'optimization': label}
                receipt['attempts'].append(record)
                try:
                    path, record['generated'] = focus_candidate(model, context, work/label, selected, family, repair)
                    result = evaluate(path, probe, checkers, work, output, label)
                    quality = trial_quality(path, result, label)
                    record.update(validation=result, rank=list(quality))
                    scored.append((path, result, quality))
                    if quality > best:
                        selected, best = path, quality
                    failures = focused_failures(result, family)
                    if not failures:
                        break
                    repair = ('\nCorrect this failed device module. Preserve the public contract and fix these errors:\n'
                              + json.dumps(failures) + '\n' + path.with_name('dense.py').read_text(encoding='utf-8'))
                except (ValueError, SyntaxError) as error:
                    record['generation_error'] = str(error)
                    repair = '\nGenerate valid self-contained Python and fix the prior rejection: ' + str(error)
    if resource_tests and best[5] < target:
        record = {'optimization': 'dense-transport'}
        receipt['attempts'].append(record)
        try:
            conv = family_winners(scored).get('conv', selected)
            entry, record['generated'] = transport_candidate(model, context, work / 'dense-transport', conv)
            result = evaluate(entry, probe, checkers, work, output, 'dense-transport')
            quality = trial_quality(entry, result, 'dense-transport')
            record.update(validation=result, rank=list(quality))
            if quality > best:
                selected, best = entry, quality
        except (ValueError, SyntaxError) as error:
            record['generation_error'] = str(error)
    winners = family_winners(scored)
    if len(winners) == 3 and any(path != selected for path in winners.values()):
        folder = work / 'composed'
        folder.mkdir()
        combined = compose(baseline, winners, folder)
        result = evaluate(combined, probe, checkers, work, output, 'composed')
        quality = trial_quality(combined, result, 'composed')
        receipt['attempts'].append({'composed': {f: c.parent.name for f, c in winners.items()},
                                    'validation': result, 'rank': list(quality)})
        if quality > best:
            selected, best = combined, quality
    receipt['optimization_result'] = {'public_median_above_2x': best[5], 'required': target,
                                      'resources_passed': best[4], 'resource_validation': best[3],
                                      'development_family_balanced_gain': best[7], 'worst_round_speedup': best[8]}
    return selected, best[0] and best[3]


PROBE_REQUEST = """Write an independent correctness probe based solely on the ACTUAL task and supplied
references. Export exactly validate(submission, device). Return a dictionary mapping unique test
IDs to plain bool, e.g. {'small_case': bool(condition)}. Use torch.allclose where appropriate.
Implement expected values with separate straightforward Torch math.
Call each required interface directly as submission.function(...) on new deterministic small inputs, including
each required variant where defined, non-aligned valid shapes and changed input and parameter tensors.
Exercise every required precision, including BF16 if specified. Check output dtype and device.
Follow the problem's placement, tolerances, and output structure. Never use the candidate as
the reference. Use direct calls rather than reflection. The copy module is available.
Do not require files, CUDA extensions, or a main block. Keep the probe concise."""


def probe_calls(path):
    module = ast.parse(path.read_bytes())
    entry = next(node for node in module.body if isinstance(node, ast.FunctionDef) and node.name == 'validate')
    parameters = entry.args.posonlyargs + entry.args.args
    if len(parameters) != 2:
        raise ValueError('The probe must take the submission and device as positional parameters')
    return {node.func.attr for node in ast.walk(entry) if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name)
            and node.func.value.id == parameters[0].arg}


def prepare_probe(model, context, required, reference, pipeline_task, work, output, receipt):
    instruction = PROBE_REQUEST
    if not pipeline_task:
        instruction += (
            '\nFor numerical correctness, compare the candidate to the independent oracle using the '
            'specified tolerance. Keep the candidate inputs and parameters on the declared devices; '
            'for a CPU oracle copy every parameter from the Task device to CPU before computing. '
            'For comparison, bring both tensor values to the same device after checking placement. '
            'For state isolation in a multi-call test, separately clone the first '
            'candidate output immediately after that call. After mutating inputs or parameters and calling '
            'again, use exact equality only between the earlier output and its saved clone. '
            'Never use exact equality between an earlier candidate output and an independently computed oracle.'
        )
    if required:
        instruction += '\nRequired interfaces from the supplied specification: ' + ', '.join(sorted(required))
    attempts = receipt['contract_probe_attempts'] = []
    feedback = ''
    for number in range(1, 3):
        probe = work / f'contract-probe-{number}.py'
        info = {'attempt': number}
        attempts.append(info)
        try:
            response = model.generate(instruction + feedback, context)
            (output / f'contract-probe-response-{number}.txt').write_text(response, encoding='utf-8')
            info['generated'] = save_module(response, probe, 'validate', probe=True)
            missing = required - probe_calls(probe)
            if missing:
                raise ValueError('Probe did not directly call: ' + ', '.join(sorted(missing)))
            if reference is not None:
                info['reference'] = calibrate_probe(probe, reference, work, output)
                receipt['contract_probe_reference'] = info['reference']
                if not info['reference']['valid']:
                    raise ValueError('Reference calibration failed: ' + json.dumps(info['reference'])[:1550])
            receipt['contract_probe'] = info['generated']
            return probe
        except (ValueError, SyntaxError) as error:
            info['error'] = str(error)
            feedback = '\nCorrect this issue from the previous probe: ' + str(error)
    receipt['contract_probe_error'] = attempts[-1]['error']
    return None

IMPLEMENTATION_REQUEST = """Write the complete implementation for the ACTUAL runtime contract.
Export every function required by the task, matching signatures, layouts, dtype, and variant semantics
exactly. Author one self-contained Python module using Torch and optional Triton, no local imports
or file access. Use the actual tensors, no memoization of results. Use a conservative correct path
for all supported shapes, then reduce transfers and temporary allocations where possible.
When the task gives CPU inputs and already-placed parameters, set device from the parameters
and explicitly move inputs with inputs_cpu.to(device=device) before arithmetic. Calling
.float() alone changes dtype and leaves the tensor on CPU. Return ready CPU tensors.
If FP32 arithmetic is required, explicitly convert all operands to FP32 on the required device
before the first math operation, including elementwise operations. Cast once at the output."""

REFERENCE_REQUEST = """
Use the supplied reference below to ground your implementation. Preserve its operand order,
weight layouts, activation order, placement, and normalization exactly wherever the actual
task retains those semantics. Match the reference's input and output types. Only change
implementation strategy and implement the additional instructions in the actual task. Write
the computations in your output module instead of importing the reference.
"""


def solve(task, manifest, model, output, started_at=None):
    output.mkdir(parents=True, exist_ok=True)
    decision = output / 'agent-decision.json'
    final = output / 'final'
    if decision.exists() or final.exists():
        raise FileExistsError(f'Agent already ran under {output}')
    start = monotonic() if started_at is None else started_at
    knowledge = (ROOT / 'knowledge.md').read_bytes()
    receipt = {'task_sha256': sha256(task).hexdigest(), 'manifest_sha256': sha256(manifest).hexdigest(),
               'knowledge_sha256': sha256(knowledge).hexdigest(), 'model': getattr(model, 'model_identity', None),
               'generation': getattr(model, 'engine', 'offline-causal-lm'), 'attempts': []}
    try:
        with TemporaryDirectory(prefix='p04-runtime-') as temp:
            work = Path(temp)
            inputs, checkers = dataset_context(json.loads(manifest), work, output)
            receipt['datasets'] = [dict(item, documents=list(item.get('documents', {}))) for item in inputs]
            input_docs, references = format_inputs(inputs)
            context = ('ACTUAL TASK FILE:\n' + task.decode('utf-8-sig')
                       + '\n\nACTUAL DATASET MANIFEST:\n' + manifest.decode('utf-8-sig')
                       + '\n\nDECLARED DATASET CONTENTS (reference material):\n'
                       + input_docs + '\n\nGENERAL ENGINEERING NOTES:\n' + knowledge.decode('utf-8'))
            if references:
                receipt['reference_context_sha256'] = sha256(references.encode('utf-8')).hexdigest()
                context += '\n\nMATHEMATICAL REFERENCES PROVIDED FOR THIS RUN:\n' + references
            pipeline_task = bool(checkers and standard_p04_contract(task, inputs))
            required = {'run_pipeline'} if pipeline_task else declared_exports(task, inputs)
            reference = checkers[0][1].with_name('reference.py') if pipeline_task else declared_reference(inputs, required)
            receipt['contract_route'] = 'published-p04' if pipeline_task else 'task-specified'
            receipt['required_exports'] = sorted(required)
            if reference:
                receipt['contract_reference'] = reference.name
            probe = prepare_probe(model, context, required, reference, pipeline_task, work, output, receipt)

            selected, selected_result, best, validated = None, None, None, False
            feedback = ''
            previous = None
            cuda_pipeline = pipeline_task and os.environ.get('P04_TASK_DEVICE', 'cuda:0').startswith('cuda')
            for attempt in range(1, 4):
                stage = work / f'attempt-{attempt}'
                candidate = stage / 'submission.py'
                record = {'attempt': attempt}
                receipt['attempts'].append(record)
                try:
                    if cuda_pipeline and attempt <= 2:
                        candidate, generated = transport_candidate(model, context, stage, repair=feedback)
                        generated['transport'] = 'bounded-pinned'
                    else:
                        stage.mkdir()
                        generated = (repair_placement(task, previous[1], previous[0], candidate)
                                     if pipeline_task and previous else None)
                        if generated is None:
                            instruction = IMPLEMENTATION_REQUEST + (REFERENCE_REQUEST if references else '') + feedback
                            if cuda_pipeline:
                                instruction += ('\nFor this fallback use pageable input and output, bounded row chunks, '
                                                'and no pinned allocation or persistent buffers.')
                            if required:
                                instruction += '\nRequired exports: ' + ', '.join(sorted(required))
                            generated = save_module(model.generate(instruction, context), candidate)
                        if cuda_pipeline and requests_pinned_memory(candidate):
                            raise ValueError('The pageable fallback requested additional pinned storage')
                    record['generated'] = generated
                    result = evaluate(candidate, probe, checkers, work, output, attempt)
                    result['missing_exports'] = sorted(required - set(generated['exports']))
                    if 'transport' in generated:
                        result['missing_exports'] = []
                    previous = None if 'repair' in generated or 'transport' in generated else (candidate, result)
                    quality = rank(result, probe, checkers)
                    complete = quality[0] and (pipeline_task or probe is not None)
                    priority = (complete, -len(result['missing_exports']), *quality[1:])
                    record.update(validation=result, rank=list(quality))
                    if best is None or priority > best:
                        best, selected, selected_result, validated = priority, candidate, result, complete
                    if complete and (pipeline_task or all(
                        gain >= 1. for suite in result['course'] for gain in suite['gains']
                    )):
                        break
                    failures = [test for suite in result['course'] for test in suite['correctness'] if not test['passed']]
                    source = candidate.with_name('dense.py') if 'transport' in generated else candidate
                    feedback = ('\nRevise the preceding candidate. Preserve passing semantics, fix failing '
                                'requirements and improve end-to-end performance when correct.\nCandidate:\n'
                                + source.read_text(encoding='utf-8') + '\nLatest validation:\n'
                                + json.dumps({'failures': failures[:6], 'probe': result['probe'],
                                              'missing_exports': result['missing_exports'],
                                              'errors': result['errors'], 'rank': quality}, ensure_ascii=False)[:4500]
                                + '\nReturn a corrected module. Recheck the operand shapes and actual devices '
                                  'against the mathematical reference before answering.')
                except (ValueError, SyntaxError) as error:
                    record['generation_error'] = str(error)
                    feedback = '\nGenerate valid self-contained Python. Previous error: ' + str(error)
            if selected is None:
                raise ValueError('The model did not produce usable Python')
            if validated and pipeline_task:
                selected, validated = optimize(model, context, selected, selected_result, probe, checkers,
                                                work, output, receipt)
            staging = output / '.final-staging'
            staging.mkdir(exist_ok=False)
            for source in selected.parent.rglob('*.py'):
                target = staging / source.relative_to(selected.parent)
                target.parent.mkdir(exist_ok=True, parents=True)
                shutil.copyfile(source, target)
            staging.replace(final)
            receipt.update(status='validated' if validated else 'partial', selected=selected.parent.name,
                           final_sha256=sha256((final / 'submission.py').read_bytes()).hexdigest(),
                           component_sha256={p.relative_to(final).as_posix(): sha256(p.read_bytes()).hexdigest()
                                             for p in sorted(final.rglob('*.py'))})
    except Exception as error:
        receipt.update(status='failed', error=str(error))
        raise
    finally:
        receipt['elapsed_seconds'] = monotonic() - start
        write_json(decision, receipt)


def main():
    start = monotonic()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--task-file', type=Path, required=True)
    parser.add_argument('--dataset-manifest', type=Path, required=True)
    parser.add_argument('--model-path', type=Path, required=True)
    args = parser.parse_args()
    task, manifest = args.task_file.read_bytes(), args.dataset_manifest.read_bytes()
    model_path = args.model_path.resolve()
    output = Path(os.environ['COURSE_OUTPUT_DIR']).resolve()
    if any(model_path.glob('*-00001-of-00003.gguf')):
        with LlamaModel(model_path, output / 'llama-server.log') as model:
            solve(task, manifest, model, output, start)
        return
    if not (model_path / 'config.json').is_file() and (model_path / 'model' / 'config.json').is_file():
        model_path /= 'model'
    if not (model_path / 'config.json').is_file():
        parser.error(f'No local model snapshot at {model_path}')
    solve(task, manifest, CodeModel(model_path), output, start)


if __name__ == '__main__':
    main()
