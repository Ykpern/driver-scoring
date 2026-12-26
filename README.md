# Driver Behavior Scoring

The goal is to make a simple synthetic driving score explainable: instead of presenting one number, the report shows which kinds of observations influence it.

[![Tests](https://github.com/Ykpern/driver-scoring/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/driver-scoring/actions/workflows/tests.yml)

## Why exposure matters in a synthetic score

Driver `a` contributes one ordinary sample; `b` contributes one above the supplied speed limit and with hard braking. The model ranks `b` highest for its illustrative risk score. Neither one-sample session establishes real driving behavior.

| Measurement | Result | Report field |
| --- | --- | --- |
| Core driver summary | 2 items (see full report) | `drivers` |
| Highest-ranked synthetic risk ID | `"b"` | `engineering_analysis.highest_risk` |
| Per-driver exposure and rates | 2 items; first: `{"driver": "a", "exposure": 1, "speeding_rate": 0.0, "harsh_braking_rate": 0.0, "risk": 0.0, "risk_rank": 1}` | `engineering_analysis.drivers` |

`sessions` contains driver IDs and samples with speed, speed limit in km/h and acceleration in m/s².

Fixture: [`examples/scenario.json`](examples/scenario.json). Fields — `sessions`: array (2 items; object).

## Separate event counts from rates

The model assigns penalties for demo speed and acceleration/braking thresholds. The workflow groups sessions by driver. The risk profiler normalizes excess speed and harsh braking by sample count and builds a ranking, exposing the separate contributing rates.

A long observation can contain more events simply because it has more samples. Normalizing counts by exposure makes that distinction explicit; the chosen thresholds and weights are not validated safety assessments.

### Driver exposure and synthetic risk ranking

The independent model normalizes overspeed and harsh-braking observations by sample count, then ranks driver summaries.

```mermaid
flowchart LR
    A["Driver sessions"] --> B{"Samples present?"}
    B -->|No| X["Reject empty session"]
    B -->|Yes| C["Accumulate speed above limit"]
    B -->|Yes| D["Count speeding samples"]
    B -->|Yes| E["Count harsh braking samples"]
    C --> F["Divide risk contributions by exposure"]
    D --> G["Calculate speeding rate"]
    E --> H["Calculate braking rate"]
    F --> I["Driver risk profile"]
    G --> I
    H --> I
    I --> J["Sort drivers by risk and assign ranks"]
```

## Interpretation limits

This is not a validated safety, insurance or driver assessment model. Sample count is not a substitute for actual driving exposure.

Further work: Use validated real-world calibration before considering any actual driver or safety assessment.

## Repeat the experiment

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/driver-scoring.git
cd driver-scoring
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Implementation entry points

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`driving_score.py`](driving_score.py) | Compute threshold-based score | `score` |
| [`driver_report.py`](driver_report.py) | Driver comparison report (scenario orchestration) | `base_run`, `run` |
| [`risk_profile.py`](risk_profile.py) | Normalize exposure and risk factors | `analyze` |

## Follow-up experiment

Change a sample from below-limit speed to above-limit speed and observe how the component rates change.

<details>
<summary>Run multiple inputs — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>

## Reproduce the checks

[`test_risk_profile.py`](test_risk_profile.py) checks the sample invariants, including:

```python
self.assertEqual(report['highest_risk'], 'b')
self.assertEqual(report['drivers'][0]['speeding_rate'], 0)
```

Core checks: Perfect baseline, event counts and score reduction on adverse synthetic samples.

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_driving_score.py
python test_driver_report.py
python test_server.py
python test_risk_profile.py
python test_client.py
python test_batch_runner.py
```
