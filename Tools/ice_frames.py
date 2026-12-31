"""Read IceRoom -iceTour -iceTrace logs without starting or modifying the player."""
from argparse import ArgumentParser
from collections import defaultdict
from math import ceil, isfinite
from pathlib import Path
from statistics import mean

NAMES = ('wall', 'front', 'pastry', 'cooler')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def groups(mask):
    return '+'.join(name for i, name in enumerate(NAMES) if mask & (1 << i)) or 'none'


def times(samples):
    values = sorted(samples)
    pct = lambda p: values[ceil(len(values) * p) - 1]
    return (f'{len(values):4d}   {mean(values):6.2f} {pct(.50):6.2f} {pct(.95):6.2f} '
            f'{pct(.99):6.2f} {values[-1]:6.2f}   {sum(x > 1000 / 30 for x in values):3d}')


def report(path):
    rows = defaultdict(dict)
    draws = None
    for line in path.read_text(encoding='utf-8', errors='replace').splitlines():
        if line.startswith('ICE_DRAWS '):
            require(draws is None, 'Multiple tours')
            draws = [int(n) for n in line.split()[1:]]
        if line.startswith(('ICE_SPAN ', 'ICE_PLANES ', 'ICE_NATIVE ', 'ICE_LEAD_ROW ')):
            key, frame, *fields = line.split()
            series = rows[key]
            key_id = int(frame)
            require(key_id not in series, f'Duplicate {key} row {frame}')
            series[key_id] = fields
        elif line.startswith(('ICE_PACE_DEVICE ', 'ICE_WINDOW ', 'ICE_LOOP ', 'ICE_ROUTE_STATS ', 'ICE_COMPLETED ')):
            print(line)
    require(draws and draws[0] > 0, 'Missing ICE_DRAWS')
    frames, count, wet = draws
    for key in ('ICE_SPAN', 'ICE_PLANES'):
        require(set(rows[key]) == set(range(frames)), 'Incomplete ' + key)
    if rows['ICE_LEAD_ROW']:
        require(set(rows['ICE_LEAD_ROW']) == set(range(frames)), 'Incomplete ICE_LEAD_ROW')
    sums = 0
    totals = []
    segments = defaultdict(list)
    variants = defaultdict(list)
    forced = defaultdict(int)
    pixels = 0
    for i in range(frames):
        section, calls, move, mirrors, main, total = rows['ICE_SPAN'][i]
        mask, fan, area, saved = map(int, rows['ICE_PLANES'][i])
        dt = float(total)
        require(isfinite(dt) and dt > 0 and 0 <= mask < 16 and fan & mask == fan, f'Invalid frame {i}')
        require(int(calls) == bin(mask).count('1') and (area > 0) == bool(mask), f'Pass mismatch at {i}')
        require(saved >= 0 and area >= 0, f'Geometry mismatch at {i}')
        pixels += area
        sums += int(calls)
        totals.append(dt)
        segments[int(section)].append(dt)
        variants[mask].append(dt)
        for bit, pane in enumerate(NAMES):
            forced[pane] += bool(fan & (1 << bit))
    require(sums == count, 'Reflection total disagrees with ICE_DRAWS')
    print(f'{count} planar passes, {pixels / 1e6:.1f} MP before mips, {wet} wet reflections')
    print('Fan-only redraws', dict(forced))
    print('Route interval in ms. Same-frame groupings include queue and clock delays.')
    print('group                         n     mean    p50    p95    p99    max   >33')
    print(f'{"all":26s} {times(totals)}')
    for key in sorted(variants):
        print(f'{groups(key):26s} {times(variants[key])}')
    for key in sorted(segments):
        print(f'{"section "+str(key):26s} {times(segments[key])}')
    if rows['ICE_LEAD_ROW']:
        print(f'{"readback waits":26s} {times(float(r[1]) for r in rows["ICE_LEAD_ROW"].values())}')
    if rows['ICE_NATIVE']:
        stamps = [int(r[0]) for r in rows['ICE_NATIVE'].values()]
        require(all(x < y for x, y in zip(stamps, stamps[1:])), 'Unordered native timestamps')
        print('Native samples by arrival, not aligned to camera steps. Zero-only counters unavailable.')
        for k, name in enumerate(('main thread', 'present wait', 'render thread', 'GPU'), 1):
            samples = [float(r[k]) for r in rows['ICE_NATIVE'].values()]
            if all(isfinite(t) and t >= 0 for t in samples) and max(samples):
                print(f'{name:26s} {times(samples)}')
    print('ICE_FRAMES_OK')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('log', type=Path)
    report(parser.parse_args().log)
