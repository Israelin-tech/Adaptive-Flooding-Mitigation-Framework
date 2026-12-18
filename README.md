# Adaptive Cyber Security Framework for Flooding Attack Mitigation

GitHub-ready research prototype based on the supplied patent application
(Application No. 202441027233), including the amended claims.

## Implemented workflow

1. SmartAdapt Ledger (SAL) nodes collect synthetic network telemetry and switch
   between high-performance and energy-saving modes.
2. A local hash-chained SmartAdapt Ledger stores tamper-evident telemetry and
   remediation records.
3. DyADT preprocesses telemetry, selects influential features dynamically,
   detects anomalies, and adjusts sensitivity using temporal and Geo-IP context.
   VPN observations are handled without depending solely on Geo-IP.
4. Threats are classified as high, medium, or low severity.
5. Severity-specific smart-contract actions are simulated.
6. SAL self-healing and periodic DyADT retraining are demonstrated.
7. A Streamlit dashboard displays metrics, detections and remediation logs.

> **Prototype limitation:** This is a research demonstration, not a production
> cloud security system. The ledger is a local hash chain, not a distributed
> consensus blockchain or Hyperledger Fabric deployment. Remediation is
> simulated: the program does not block real IP addresses, modify firewall
> rules, isolate real machines, or generate network attacks. All traffic is
> synthetic. Only test systems you own or are explicitly authorized to assess.

## Requirements

- Python 3.10+
- Windows, Linux or macOS
- VS Code recommended

## Install

### Windows PowerShell

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, use Command Prompt:
` .venv\Scripts\activate.bat `

### Linux/macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run the model

```bash
python run_experiment.py
```

Generated files are saved in `data/runtime/`:
- `experiment_events.csv`
- `detection_results.csv`
- `remediation_log.csv`
- `ledger.jsonl`
- `summary.json`

Launch the dashboard:

```bash
streamlit run app.py
```

Open the local URL printed in the terminal, normally `http://localhost:8501`.
Click **Run demonstration** in the sidebar.

Run tests:

```bash
python -m unittest discover -s tests -v
```

## Repository layout

```text
patent_flooding_mitigation/
├── app.py
├── run_experiment.py
├── requirements.txt
├── README.md
├── .gitignore
├── src/patent_model/
│   ├── __init__.py
│   ├── config.py
│   ├── traffic.py
│   ├── sal.py
│   ├── ledger.py
│   ├── dyadt.py
│   ├── remediation.py
│   └── pipeline.py
├── tests/test_core.py
└── data/runtime/.gitkeep
```

## Patent-to-code mapping

| Amended claim / drawing concept | Prototype file |
|---|---|
| SAL node telemetry collection | `sal.py`, `traffic.py` |
| High-performance / energy-saving modes | `sal.py` |
| SmartAdapt Ledger and embedded contract-template concept | `ledger.py`, `remediation.py` |
| DyADT preprocessing and dynamic feature selection | `dyadt.py` |
| Temporal and Geo-IP sensitivity adjustment | `dyadt.py` |
| VPN-aware feature handling | `dyadt.py` |
| High / medium / low severity | `dyadt.py` |
| Severity-based remediation | `remediation.py` |
| Self-healing SAL node demonstration | `sal.py`, `pipeline.py` |
| Event-triggered and periodic retraining | `dyadt.py`, `pipeline.py` |
| Monitoring loop and dashboard | `pipeline.py`, `app.py` |

The patent's DyADT terminology is represented here by a decision-tree-based
prototype with adaptive feature selection. The supplied claim text does not
require that this exact internal ML implementation be used.

## GitHub upload

Create an empty GitHub repository, for example
`adaptive-flooding-attack-mitigation`. In the project directory:

```bash
git init
git add .
git commit -m "Initial adaptive flooding mitigation prototype"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/adaptive-flooding-attack-mitigation.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username. Do not commit passwords,
API keys, confidential datasets or private prosecution documents.

## Research evaluation guidance

Report precision, recall, F1-score, false-positive rate, detection latency,
ledger verification status and resource overhead across repeated runs. Do not
present synthetic demonstration metrics as real-world cloud performance.
For a publication-quality evaluation, validate using a suitable public dataset
or an authorized isolated cloud testbed, document preprocessing, avoid
train/test leakage (prefer time- or source-separated splits), and compare
against baseline detectors.
