import numpy as np
import pandas as pd

FEATURES = [
    "packets_per_sec", "avg_packet_size", "request_rate",
    "unique_source_ips", "syn_ratio", "interarrival_ms",
    "geo_risk", "hour_deviation", "vpn_flag", "traffic_entropy"
]

def _make_rows(n, attack, rng):
    rows = []
    for _ in range(n):
        if attack:
            pps = rng.uniform(900, 6000)
            request_rate = rng.uniform(700, 5200)
            packet_size = rng.normal(420, 120)
            syn_ratio = rng.uniform(0.65, 1.0)
            interarrival = rng.uniform(0.05, 2.0)
            unique_ips = rng.integers(1, 90)
            entropy = rng.uniform(0.2, 0.85)
            geo_risk = rng.uniform(0.35, 1.0)
        else:
            pps = rng.uniform(5, 650)
            request_rate = rng.uniform(3, 500)
            packet_size = rng.normal(780, 220)
            syn_ratio = rng.uniform(0.0, 0.45)
            interarrival = rng.uniform(2.0, 180)
            unique_ips = rng.integers(1, 180)
            entropy = rng.uniform(0.25, 1.0)
            geo_risk = rng.uniform(0.0, 0.65)
        hour = int(rng.integers(0, 24))
        rows.append({
            "packets_per_sec": float(max(1, pps)),
            "avg_packet_size": float(np.clip(packet_size, 40, 1500)),
            "request_rate": float(max(1, request_rate)),
            "unique_source_ips": int(unique_ips),
            "syn_ratio": float(syn_ratio),
            "interarrival_ms": float(max(0.01, interarrival)),
            "geo_risk": float(geo_risk),
            "hour_deviation": float(min(abs(hour - 14) / 12, 1.0)),
            "vpn_flag": int(rng.random() < (0.30 if attack else 0.12)),
            "traffic_entropy": float(entropy),
            "hour": hour,
            "source_ip": f"198.51.100.{int(rng.integers(1, 250))}",
            "label": int(attack),
            "traffic_type": "simulated_flood" if attack else "normal"
        })
    return rows

def make_training_data(n_samples=2400, seed=42):
    rng = np.random.default_rng(seed)
    n_attack = n_samples // 2
    rows = _make_rows(n_samples - n_attack, False, rng)
    rows += _make_rows(n_attack, True, rng)
    return pd.DataFrame(rows).sample(frac=1, random_state=seed).reset_index(drop=True)

def make_demo_stream(seed=7):
    rng = np.random.default_rng(seed)
    rows = _make_rows(24, False, rng)
    rows += _make_rows(12, True, rng)
    rows += _make_rows(8, False, rng)
    rows += _make_rows(8, True, rng)
    frame = pd.DataFrame(rows)
    frame.insert(0, "observation_id", range(1, len(frame) + 1))
    return frame
