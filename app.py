import argparse
import csv
import json

def score(rows):
    rows = list(rows)
    if not rows:
        raise ValueError('No telemetry')
    counts = {'rapid_acceleration': 0, 'hard_braking': 0, 'speeding': 0}
    for r in rows:
        a = float(r['acceleration_ms2'])
        v = float(r['speed_kmh'])
        limit = float(r['limit_kmh'])
        counts['rapid_acceleration'] += a > 2.5
        counts['hard_braking'] += a < -3
        counts['speeding'] += v > limit + 5
    penalty = 100 * (2 * counts['hard_braking'] + counts['rapid_acceleration'] + counts['speeding']) / (4 * len(rows))
    return {'score': round(max(0, 100 - penalty), 1), 'sample_count': len(rows), 'events': counts}
if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('csv')
    a = p.parse_args()
    with open(a.csv, newline='') as f:
        print(json.dumps(score(csv.DictReader(f)), indent=2))
