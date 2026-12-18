import json
import pandas as pd
from .config import Settings
from .traffic import make_training_data, make_demo_stream
from .sal import SALNode
from .ledger import SmartAdaptLedger
from .dyadt import DyADT
from .remediation import execute_remediation

def run_experiment(settings=None, seed=7):
    settings = settings or Settings()
    settings.ensure_dirs()
    if settings.ledger_path.exists():
        settings.ledger_path.unlink()

    training = make_training_data(settings.training_samples, settings.random_seed)
    detector = DyADT(settings.base_detection_threshold, settings.random_seed)
    initial_metrics = detector.fit(training)
    stream = make_demo_stream(seed)
    nodes = [SALNode("SAL-01"), SALNode("SAL-02"), SALNode("SAL-03")]
    ledger = SmartAdaptLedger(settings.ledger_path)
    detections, remediations, collected, recent = [], [], [], []

    for idx, row in stream.iterrows():
        raw = row.to_dict()
        node = nodes[idx % len(nodes)]
        observation = node.collect(raw)
        collected.append(observation)
        ledger.append("NETWORK_TELEMETRY", observation)

        detection = detector.detect_one(pd.Series(observation))
        detections.append({
            **raw, **detection, "sal_node": node.node_id, "sal_mode": node.mode
        })
        if detection["anomaly_detected"]:
            action = execute_remediation(detection, observation)
            remediations.append(action)
            ledger.append("REMEDIATION", action)
        recent.append(raw)

        if idx == 31:
            ledger.append("SAL_SELF_HEALING", node.diagnose_and_heal("NetworkAttack"))

        if (idx + 1) % settings.retrain_every == 0:
            metrics = detector.retrain(recent[-120:])
            ledger.append("MODEL_RETRAINING", {
                "after_observations": idx + 1,
                "training_metrics": metrics,
                "selected_features": detector.selected_features
            })

    detections_df = pd.DataFrame(detections)
    remediations_df = pd.DataFrame(remediations)
    events_df = pd.DataFrame(collected)
    settings.output_dir.mkdir(parents=True, exist_ok=True)
    events_df.to_csv(settings.output_dir / "experiment_events.csv", index=False)
    detections_df.to_csv(settings.output_dir / "detection_results.csv", index=False)
    remediations_df.to_csv(settings.output_dir / "remediation_log.csv", index=False)

    ledger_ok, ledger_message = ledger.verify()
    summary = {
        "observations": int(len(detections_df)),
        "anomalies_detected": int(detections_df["anomaly_detected"].sum()),
        "high_severity": int((detections_df["severity"] == "HIGH").sum()),
        "medium_severity": int((detections_df["severity"] == "MEDIUM").sum()),
        "low_severity": int((detections_df["severity"] == "LOW").sum()),
        "normal": int((detections_df["severity"] == "NORMAL").sum()),
        "training_metrics_initial": initial_metrics,
        "selected_features_final": detector.selected_features,
        "retraining_cycles": detector.training_count - 1,
        "ledger_verified": ledger_ok,
        "ledger_message": ledger_message,
        "ledger_entries": ledger.count(),
        "note": "Synthetic demonstration only; not real-world attack performance."
    }
    with (settings.output_dir / "summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)
    return {"summary": summary, "detections": detections_df,
            "remediations": remediations_df, "events": events_df}
