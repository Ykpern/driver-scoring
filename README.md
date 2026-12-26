# Driver Behavior Scoring

[![Tests](https://github.com/Ykpern/driver-scoring/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/driver-scoring/actions/workflows/tests.yml)

The goal is to make a simple synthetic driving score explainable: instead of presenting one number, the report shows which kinds of observations influence it.

## How it works

The model assigns penalties for demo speed and acceleration/braking thresholds. The workflow groups sessions by driver. The risk profiler normalizes excess speed and harsh braking by sample count and builds a ranking, exposing the separate contributing rates.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/driver-scoring.git
cd driver-scoring
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`sessions` contains driver IDs and samples with speed, speed limit in km/h and acceleration in m/s².

| Field | Shape in the fixture |
| --- | --- |
| `sessions` | array (2 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "sessions": [
    {
      "driver": "a",
      "samples": [
        {
          "speed_kmh": 40,
          "limit_kmh": 50,
          "acceleration_ms2": 0
        }
      ]
    },
    {
      "driver": "b",
      "samples": [
        {
          "speed_kmh": 90,
          "limit_kmh": 50,
          "acceleration_ms2": -4
        }
      ]
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `drivers` | Core driver summary | 2 items (see full report) |
| `engineering_analysis.highest_risk` | Highest-ranked synthetic risk ID | `"b"` |
| `engineering_analysis.drivers` | Per-driver exposure and rates | 2 items; first: `{"driver": "a", "exposure": 1, "speeding_rate": 0.0, "harsh_braking_rate": 0.0, "risk": 0.0, "risk_rank": 1}` |

The `engineering_analysis` section comes from `risk_profile.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Change a sample from below-limit speed to above-limit speed and observe how the component rates change.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`driving_score.py`](driving_score.py) | Compute threshold-based score. |
| [`driver_report.py`](driver_report.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`risk_profile.py`](risk_profile.py) | Normalize exposure and risk factors. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

Core checks: Perfect baseline, event counts and score reduction on adverse synthetic samples.

The scenario and `risk_profile.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_risk_profile.py`](test_risk_profile.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['highest_risk'], 'b')
self.assertEqual(report['drivers'][0]['speeding_rate'], 0)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_driving_score.py
python test_driver_report.py
python test_server.py
python test_risk_profile.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

This is not a validated safety, insurance or driver assessment model. Sample count is not a substitute for actual driving exposure.

A natural next step would be to use validated real-world calibration before considering any actual driver or safety assessment.
