"""Compare a single publisher log with one subscriber log from the same run."""
import csv
import sys
from pathlib import Path
from statistics import mean


def compare(source, received):
    published, skipped = set(), set()
    for row in source:
        seq = int(row['seq'])
        if seq in published or seq in skipped:
            raise ValueError('repeated source ID')
        {'skipped': skipped, 'published': published}[row['event']].add(seq)
    ages = {}
    duplicates = 0
    for row in received:
        seq = int(row['seq'])
        if seq not in published:
            raise ValueError(f'no publish record for {seq}; check run or shutdown')
        if seq in ages:
            duplicates += 1
        else:
            ages[seq] = float(row['latency_ms']) if 'latency_ms' in row else None
    return dict(generated=len(published)+len(skipped), skipped=len(skipped),
                published=len(published), unique_received=len(ages),
                not_observed=sorted(published - ages.keys()), duplicates=duplicates,
                mean_age_ms=round(mean(ages.values()), 2) if ages and None not in ages.values() else None)


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    with (folder/'source.csv').open() as a, (folder/'telemetry.csv').open() as b:
        rows = list(csv.DictReader(a))
        if [int(row['seq']) for row in rows] != list(range(1, 101)):
            sys.exit('Incomplete source log: expected IDs 1 through 100')
        print(compare(rows, csv.DictReader(b)))
