"""Recompute the R45 question from the frozen R21 true-GPU narrow-conv data."""

import argparse
from hashlib import sha256
import json
from math import ceil, isfinite
from pathlib import Path
from statistics import median


HERE = Path(__file__).resolve().parent
RAW_SHA = 'aed05aebe0895c57822311ce90f210583da5151aee226ac6907aa2a65e071335'
BINDING_SHA = 'd213f6d2385597b7bfcf77cdb9664adfab50bebf99d40bde0ff3144929d39422'
BUILDER_SHA = '29271e1c35986e9b5ab4ea4b6d688d2a415946cdbd01f2b9cca1c8f7a08e8f9b'
FIELDS = ('inclusive', 'torch_workspace_allocate', 'pageable_cpu_output_allocate', 'queue_call')
QUEUE = ('inclusive', 'h2d_api', 'kernel_enqueue_api', 'd2h_api', 'explicit_stream_sync')
SQUARE = {'family': 'conv', 'B': 1, 'Cin': 32, 'Cout': 8, 'H': 64, 'W': 64, 'kernel': 3}


def require(predicate, description):
    if not predicate:
        raise ValueError(description)


def raw_samples(path):
    content = path.read_bytes()
    require(sha256(content).hexdigest() == RAW_SHA, 'Not the exact frozen R21 native receipt')
    doc = json.loads(content)
    report = doc['report']
    require(doc['platform'] == 'SUCCEEDED' and report['mode'] == 'RTX 5090 Task diagnostic' and 'RTX 5090' in report['gpu'],
            'Expected the successful true R21 GPU Worker')
    source = doc['launch']['source_sha256']
    require(source['independent-r16/binding.cpp'] == BINDING_SHA and source['independent-r21/build.py'] == BUILDER_SHA,
            'Exact source anchors changed')
    observed = report['cases']['narrow-64']
    require(observed['workload'] == SQUARE and observed['fresh_and_bitwise'] is True
            and observed['pageable_input_and_output'] is True and set(report['public']) == {'r16', 'r21'}
            and all(len(rows) == 9 and all(value is True for value in rows.values()) for rows in report['public'].values()),
            'R21 shape, numerical or host-memory gates differ')
    groups = []
    for r in observed['rounds']:
        arm = r['arms']['r21']
        groups.append({'stream': r['stream'], 'order': r['order'], 'binding_ns': arm['binding_rows_ns'],
                       'queue_ns': arm['queue_rows_ns'], 'r16_host_ns': r['arms']['r16']['samples_ns'],
                       'r21_host_ns': arm['samples_ns']})
    traces = []
    for row in observed['cupti_rows']:
        copy = row['memcpy']['d2h']
        require(copy['matched_api'] is True and 'Pageable' in copy['trace_name'] and '_convolution' in row['kernel_name'],
                'R21 trace lacks correlated ordinary output movement')
        traces.append({'kernel_us': row['kernel_us'], 'kernel_end_minus_d2h_api_start_us': -copy['api_start_minus_kernel_end_us']})
    return {'r21_archive_sha256': RAW_SHA, 'workload': SQUARE, 'host_timer_rounds': groups, 'separate_cupti_windows': traces}


def distribution(values):
    values = sorted(values)
    return {'median_ns': median(values), 'p95_nearest_rank_ns': values[ceil(.95 * len(values)) - 1], 'max_ns': values[-1]}


def summarize(data):
    require(data['r21_archive_sha256'] == RAW_SHA and data['workload'] == SQUARE, 'Unexpected provenance or workload')
    rounds = data['host_timer_rounds']
    require([r['stream'] for r in rounds] == ['default', 'alternate', 'default'] and all(
            len(r['binding_ns']) == len(r['queue_ns']) == len(r['r16_host_ns']) == len(r['r21_host_ns']) == 20 for r in rounds),
            'Expected three ordered blocks of twenty host calls')
    allocation = FIELDS[2]
    points = []
    by_round = []
    for round_index, group in enumerate(rounds, 1):
        require(group['order'] == (['r16', 'r21'] if round_index % 2 else ['r21', 'r16']), 'Arm order differs')
        for index, (b, q, r16, r21) in enumerate(zip(group['binding_ns'], group['queue_ns'], group['r16_host_ns'],
                                                   group['r21_host_ns'], strict=True), 1):
            require(set(b) == set(FIELDS) and set(q) == set(QUEUE) and all(type(x) is int and x >= 0 for x in [*b.values(), *q.values(), r16, r21])
                    and r21 >= b['inclusive'] >= sum(b[field] for field in FIELDS[1:])
                    and b['queue_call'] >= q['inclusive'] >= sum(q[field] for field in QUEUE[1:]),
                    'Unexpected, missing or inconsistent native timing interval')
            points.append({'round': round_index, 'call': index, 'stream': group['stream'],
                           'binding_ns': b, 'queue_ns': q, 'r16_host_ns': r16, 'r21_host_ns': r21})
        by_round.append({'round': round_index, 'stream': group['stream'], **distribution([b[allocation] for b in group['binding_ns']])})
    shells = data['separate_cupti_windows']
    require(len(shells) == 7 and all(isfinite(row['kernel_end_minus_d2h_api_start_us']) and row['kernel_us'] > 0 for row in shells),
            'Expected exactly seven valid profiler windows')
    windows = [x['kernel_end_minus_d2h_api_start_us'] for x in shells]
    return {'host_samples': len(points), 'r21_archive_sha256': RAW_SHA,
            'native_binding_intervals': {name: distribution([p['binding_ns'][name] for p in points]) for name in FIELDS},
            'output_allocation_per_round': by_round,
            'output_allocation_over_5us': [p for p in points if p['binding_ns'][allocation] > 5000],
            'historical_separate_profiler': {'samples': len(windows), 'kernel_end_minus_d2h_start_us':
                                             {'min': min(windows), 'median': median(windows), 'max': max(windows)}}}


def json_bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw-r21', type=Path, help='Internal exact R21 readback for sanitized extraction')
    parser.add_argument('--write-samples', type=Path, help='New path for allowlisted sampled intervals')
    parser.add_argument('--samples', type=Path, default=HERE / 'r21-narrow-samples.json')
    args = parser.parse_args()
    if args.write_samples and args.raw_r21 is None:
        parser.error('--write-samples requires the exact --raw-r21 receipt')
    data = raw_samples(args.raw_r21) if args.raw_r21 is not None else json.loads(args.samples.read_bytes())
    summary = summarize(data)
    if args.write_samples:
        with args.write_samples.open('xb') as output:
            output.write(json_bytes(data))
    print(json_bytes(summary).decode(), end='')


if __name__ == '__main__':
    main()
