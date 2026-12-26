# Driver Behavior Scoring

Analyze synthetic speed and acceleration data, count acceleration, braking and speed-limit events, and compute an explainable demonstration score. Do not use as an actual safety or insurance rating.

## Run

```sh
python app.py sample.csv
```

## Test

```sh
python test_app.py
```

This educational prototype uses Python 3.10+ and the standard library.

## Design and implementation

**Domain:** Telemetry analytics

Classify each sample against demonstration acceleration, braking and speed thresholds, then calculate a normalized penalty.

## Data contract and behavior

CSV expects speed_kmh, limit_kmh and acceleration_ms2. Output includes count and score. The score is illustrative.

## Repository structure

| File | Responsibility |
|---|---|
| app.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_app.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Perfect baseline, event counts and score reduction on adverse synthetic samples.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Use validated real-world calibration before considering any actual driver or safety assessment.
