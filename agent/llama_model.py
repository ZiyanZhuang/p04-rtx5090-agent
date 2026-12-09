"""Run a pinned GGUF model as a private, local code-generation process."""

from hashlib import sha256
import json
import os
from pathlib import Path
import socket
import subprocess
from time import monotonic, sleep
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def messages_for(instruction, context):
    return [
        {'role': 'system', 'content': 'You are a course GPU programming agent. Read the actual task '
         'and declared input data. Follow their numerical and interface contract. Your output must be '
         'one self-contained Python module in one Python code block. No explanation or commands.'},
        {'role': 'user', 'content': context + '\n\nYOUR CURRENT ACTION:\n' + instruction},
    ]


class LlamaModel:
    engine = 'offline-llama.cpp'

    def __init__(self, weights, log):
        runtime = weights.parent / 'llama-b13098-cuda12'
        runtime_receipt = (runtime / 'runtime-receipt.json').read_bytes()
        model_receipt = (weights / 'model-receipt.json').read_bytes()
        config = json.loads(runtime_receipt)
        model_config = json.loads(model_receipt)
        initial = next(row for row in model_config['files'] if row['name'].endswith('-00001-of-00003.gguf'))
        for row in model_config['files']:
            if Path(row['name']).name != row['name'] or (weights / row['name']).stat().st_size != row['bytes']:
                raise ValueError('Missing or wrong-size GGUF shard')
        self.model_identity = {
            'repo': model_config['repo'], 'revision': model_config['revision'], 'runtime': config['tag'],
            'snapshot_receipt_sha256': sha256(model_receipt).hexdigest(),
            'runtime_receipt_sha256': sha256(runtime_receipt).hexdigest(),
            'cpu_moe_layers': 8, 'context': 24576, 'reasoning_effort': 'off',
        }
        self.log = log
        self.process = None
        self.client = build_opener(ProxyHandler({}), NoRedirect())
        self.tokens = int(os.environ.get('P04_AGENT_MAX_TOKENS', '4096'))
        self.model_identity['max_output_tokens'] = self.tokens
        self.environment = dict(os.environ)
        visible = self.environment.get('CUDA_VISIBLE_DEVICES') or '0'
        self.environment['CUDA_VISIBLE_DEVICES'] = visible.split(',')[0]
        paths = [str(runtime / path) for path in config['libdirs']]
        if self.environment.get('LD_LIBRARY_PATH'):
            paths.append(self.environment['LD_LIBRARY_PATH'])
        self.environment['LD_LIBRARY_PATH'] = os.pathsep.join(paths)
        self.args = [str(runtime / config['server']), '--model', str(weights / initial['name']),
                     '--alias', 'p04-local-qwen4', '--host', '127.0.0.1', '--parallel', '1',
                     '--ctx-size', '24576', '--threads', '8', '--batch-size', '512', '--ubatch-size', '256',
                     '--split-mode', 'none', '--main-gpu', '0', '--n-gpu-layers', 'auto',
                     '--fit-target', '4096', '--n-cpu-moe', '8',
                     '--override-tensor', 'per_layer_token_embd=CPU',
                     '--reasoning', 'off', '--reasoning-format', 'deepseek', '--reasoning-effort', 'off']

    def __enter__(self):
        with socket.socket() as probe:
            probe.bind(('127.0.0.1', 0))
            port = probe.getsockname()[1]
        self.endpoint = f'http://127.0.0.1:{port}'
        self.log.parent.mkdir(parents=True, exist_ok=True)
        try:
            with self.log.open('xb') as log:
                self.process = subprocess.Popen([*self.args, '--port', str(port)], env=self.environment,
                                                stdout=log, stderr=subprocess.STDOUT)
            until = monotonic() + 420
            while monotonic() < until:
                if self.process.poll() is not None:
                    raise RuntimeError(f'llama-server stopped during startup. See {self.log.name}.')
                try:
                    with self.client.open(f'{self.endpoint}/health', timeout=3) as response:
                        if json.load(response).get('status') == 'ok':
                            return self
                except (URLError, TimeoutError, ValueError):
                    pass
                sleep(2)
            raise TimeoutError(f'llama-server did not become ready. See {self.log.name}.')
        except BaseException:
            self.__exit__(None, None, None)
            raise

    def __exit__(self, exc_type, exc, traceback):
        if self.process is not None and self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()

    def generate(self, instruction, context):
        data = json.dumps({
            'model': 'p04-local-qwen4', 'messages': messages_for(instruction, context),
            'max_tokens': self.tokens, 'temperature': 0, 'stream': False,
            'chat_template_kwargs': {'reasoning_effort': 'off'},
        }).encode()
        request = Request(self.endpoint + '/v1/chat/completions', data=data,
                          headers={'Content-Type': 'application/json'})
        try:
            with self.client.open(request, timeout=420) as response:
                result = json.load(response)['choices'][0]
                text = result['message']['content']
        except HTTPError as error:
            raise ValueError(f'Local model returned HTTP {error.code}') from error
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f'Local model returned no implementation text (finish={result.get("finish_reason")})')
        return text
