"""Read declared inputs and run contract checks through the course Task executor."""

import importlib.util
import json
from pathlib import Path
import sys


def inventory(root):
    if root.is_file():
        paths = [root]
    elif root.is_dir():
        paths = [p for p in root.iterdir() if not p.is_symlink()]
        for directory in sorted(p for p in paths if p.is_dir())[:16]:
            paths.extend(p for p in directory.iterdir() if not p.is_symlink())
    else:
        raise FileNotFoundError(root)
    files = sorted(p for p in paths if p.is_file())
    names = [str(p.relative_to(root) if root.is_dir() else p.name) for p in files]
    text = [p for p in files if p.suffix.lower() in {'.md', '.txt', '.json', '.py', '.yaml', '.yml'}]
    text.sort(key=lambda p: (p.name.lower() not in {
        'contract.json', 'readme.md', 'task.md', 'reference.py', 'check.py', 'cases.json'
    }, str(p)))
    docs = {}
    remaining = 52_000
    for file in text[:24]:
        if remaining < 1024:
            break
        key = str(file.relative_to(root)) if root.is_dir() else file.name
        with file.open('rb') as stream:
            limit = min(remaining, 13_000)
            data = stream.read(limit + 1)
        docs[key] = data[:limit].decode('utf-8', errors='replace')
        if len(data) > limit:
            docs[key] += '\n[excerpt ends here]'
        remaining -= min(len(data), limit)
    return {'files': names[:160], 'documents': docs}


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def run_probe(probe, code, output, device):
    candidate = load_module(code, 'p04_generated_submission')
    check = load_module(probe, 'p04_contract_probe')
    rows = check.validate(candidate, device)
    if isinstance(rows, dict):
        rows = [{'id': name, 'passed': value} for name, value in rows.items()]
    if not isinstance(rows, list) or not rows:
        raise ValueError('The contract probe must return at least one test result')
    results = []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError(f'Contract probe result is a {type(row).__name__}, expected a dictionary')
        name = row.get('id', row.get('name'))
        passed = row.get('passed', row.get('pass'))
        if getattr(passed, 'ndim', None) == 0 and str(passed.dtype) in ('torch.bool', 'bool'):
            passed = passed.item()
        if not isinstance(name, str) or type(passed) is not bool:
            raise ValueError(f'Invalid contract test schema, keys={list(row)}, passed_type={type(passed).__name__}')
        results.append({'id': name, 'passed': passed})
    if len({row['id'] for row in results}) != len(results):
        raise ValueError('Contract probe test IDs must be unique')
    output.write_text(json.dumps(results, ensure_ascii=False), encoding='utf-8')


def run_development(package, code, output, device):
    """Check retained scratch and performance on development shapes from all three families."""
    import torch

    sys.path.insert(0, str(package))
    import check
    import reference

    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.cuda.set_device(device)
    device_origin = torch.cuda.memory_allocated(device)
    candidate = load_module(code, 'p04_generated_submission')
    caps = 512 * 1024**2
    resources = [
        {'family': 'matrix', 'M': 64289, 'K': 1024, 'N': 1024},
        {'family': 'conv', 'B': 8, 'Cin': 64, 'Cout': 64, 'H': 128, 'W': 128, 'kernel': 3},
        {'family': 'norm', 'M': 64711, 'D': 1024},
        {'family': 'matrix', 'M': 60647, 'K': 512, 'N': 1024},
        {'family': 'norm', 'M': 33767, 'D': 512},
        {'family': 'matrix', 'M': 51269, 'K': 1024, 'N': 256},
        {'family': 'norm', 'M': 32753, 'D': 1024},
        {'family': 'conv', 'B': 8, 'Cin': 32, 'Cout': 64, 'H': 128, 'W': 64, 'kernel': 1},
        {'family': 'matrix', 'M': 54377, 'K': 256, 'N': 1024},
        {'family': 'norm', 'M': 58897, 'D': 1024},
    ]
    results = {'resources': [], 'resource_history': [], 'timings': []}
    for index, workload in enumerate(resources):
        row = {'family': workload['family']}
        try:
            args = reference.make_inputs({'workload': workload, 'seed': 8700 + index}, device)
            expected = reference.run_pipeline(workload, *args)
            torch.cuda.synchronize(device)
            torch.cuda.reset_peak_memory_stats(device)
            torch.cuda.reset_peak_host_memory_stats()
            actual = candidate.run_pipeline(workload, *args)
            torch.cuda.synchronize(device)
            parameter_bytes = sum(value.untyped_storage().nbytes() for value in args[1].values())
            gpu = max(0, torch.cuda.max_memory_allocated(device) - device_origin - parameter_bytes)
            host = torch.cuda.host_memory_stats()
            pinned = host['allocated_bytes.peak']
            numerical = (actual.device.type == 'cpu' and not actual.is_pinned()
                         and check.same(actual, expected))
            row.update(device_bytes=gpu, pinned_bytes=pinned,
                       pinned_active_bytes=host.get('active_bytes.peak'), numerical=numerical,
                       passed=bool(numerical and gpu <= caps and pinned <= caps))
            del actual, expected, args
        except Exception as error:
            row.update(passed=False, error=repr(error))
        results['resource_history'].append({**row, 'workload': workload})
    for family in ('matrix', 'conv', 'norm'):
        observed = [row for row in results['resource_history'] if row['family'] == family]
        results['resources'].append({
            'family': family, 'passed': all(row['passed'] for row in observed),
            'device_bytes': max((row['device_bytes'] for row in observed if 'device_bytes' in row), default=None),
            'pinned_bytes': max((row['pinned_bytes'] for row in observed if 'pinned_bytes' in row), default=None),
            'errors': [row['error'] for row in observed if 'error' in row][:2],
        })
    timings = [
        {'family': 'matrix', 'M': 2053, 'K': 512, 'N': 256},
        {'family': 'matrix', 'M': 6149, 'K': 128, 'N': 512},
        {'family': 'conv', 'B': 1, 'Cin': 16, 'Cout': 16, 'H': 32, 'W': 128, 'kernel': 1},
        {'family': 'conv', 'B': 1, 'Cin': 16, 'Cout': 32, 'H': 16, 'W': 64, 'kernel': 3},
        {'family': 'conv', 'B': 1, 'Cin': 64, 'Cout': 16, 'H': 64, 'W': 32, 'kernel': 3},
        {'family': 'conv', 'B': 1, 'Cin': 32, 'Cout': 16, 'H': 64, 'W': 64, 'kernel': 3},
        {'family': 'conv', 'B': 1, 'Cin': 32, 'Cout': 8, 'H': 64, 'W': 64, 'kernel': 3},
        {'family': 'norm', 'M': 1085, 'D': 128},
        {'family': 'norm', 'M': 1027, 'D': 256},
        {'family': 'norm', 'M': 1543, 'D': 512},
    ]
    for index, workload in enumerate(timings):
        case = {'workload': workload, 'seed': 8800 + index}
        row = {'workload': workload, 'baseline_seconds': [], 'candidate_seconds': [], 'correct': True}
        results['timings'].append(row)
        try:
            arms = (('baseline_seconds', check.prepare(reference, case, 'p04', device)),
                    ('candidate_seconds', check.prepare(candidate, case, 'p04', device)))
            for round_index in range(3):
                values = {}
                for label, run in (arms if (index + round_index) % 2 == 0 else arms[::-1]):
                    seconds, values[label] = check.benchmark(run, device, 5, 5, host_timing=True)
                    row[label].append(seconds)
                row['correct'] &= check.same(values['baseline_seconds'], values['candidate_seconds'])
        except Exception as error:
            row.update(correct=False, error=repr(error))
    output.write_text(json.dumps(results, allow_nan=False), encoding='utf-8')


if __name__ == '__main__':
    operation, *arguments = sys.argv[1:]
    if operation == 'inventory':
        root, destination = map(Path, arguments)
        destination.write_text(json.dumps(inventory(root), ensure_ascii=False), encoding='utf-8')
    elif operation == 'probe':
        probe, code, output, device = arguments
        run_probe(Path(probe), Path(code), Path(output), device)
    elif operation == 'development':
        package, code, output, device = arguments
        run_development(Path(package), Path(code), Path(output), device)
    else:
        raise ValueError(f'Unknown Task operation: {operation}')
