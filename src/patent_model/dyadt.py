import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from .traffic import FEATURES, make_training_data

class DyADT:
    """Prototype DyADT: decision-tree detector with adaptive feature selection."""
    def __init__(self, base_threshold=0.62, seed=42):
        self.base_threshold = base_threshold
        self.seed = seed
        self.imputer = SimpleImputer(strategy="median")
        self.scaler = StandardScaler()
        self.model = DecisionTreeClassifier(
            max_depth=8, min_samples_leaf=4, class_weight="balanced", random_state=seed
        )
        self.selected_features = list(FEATURES)
        self.is_fitted = False
        self.training_count = 0
        self.metrics = {}

    def preprocess(self, frame, fit=False):
        x = frame.reindex(columns=FEATURES).copy()
        values = self.imputer.fit_transform(x) if fit else self.imputer.transform(x)
        return self.scaler.fit_transform(values) if fit else self.scaler.transform(values)

    def fit(self, frame):
        x = frame.reindex(columns=FEATURES)
        y = frame["label"].astype(int)
        x_train, x_test, y_train, y_test = train_test_split(
            x, y, test_size=0.25, random_state=self.seed, stratify=y
        )
        train_scaled = self.preprocess(x_train, fit=True)
        test_scaled = self.preprocess(x_test)
        self.model.fit(train_scaled, y_train)
        ranked = sorted(zip(FEATURES, self.model.feature_importances_), key=lambda item: item[1], reverse=True)
        selected = [name for name, importance in ranked if importance > 0.005]
        self.selected_features = selected[:7] if len(selected) >= 4 else [item[0] for item in ranked[:4]]
        predicted = self.model.predict(test_scaled)
        self.metrics = {
            "accuracy": float(accuracy_score(y_test, predicted)),
            "precision": float(precision_score(y_test, predicted, zero_division=0)),
            "recall": float(recall_score(y_test, predicted, zero_division=0)),
            "f1": float(f1_score(y_test, predicted, zero_division=0)),
            "training_samples": int(len(x_train)),
            "test_samples": int(len(x_test))
        }
        self.training_count += 1
        self.is_fitted = True
        return self.metrics

    def sensitivity_threshold(self, row):
        threshold = self.base_threshold - 0.07 * float(row.get("geo_risk", 0))
        threshold -= 0.04 * float(row.get("hour_deviation", 0))
        if int(row.get("vpn_flag", 0)):
            threshold += 0.015
        return float(np.clip(threshold, 0.48, 0.75))

    def detect_one(self, row):
        if not self.is_fitted:
            raise RuntimeError("DyADT must be trained before detection.")
        frame = pd.DataFrame([{feature: row.get(feature, np.nan) for feature in FEATURES}])
        scaled = self.preprocess(frame)
        probability = float(self.model.predict_proba(scaled)[0][1])
        threshold = self.sensitivity_threshold(row)
        geo_component = 0.0 if int(row.get("vpn_flag", 0)) else 0.10 * float(row.get("geo_risk", 0))
        temporal_component = 0.08 * float(row.get("hour_deviation", 0))
        rate_component = 0.10 * float(np.clip((float(row.get("request_rate", 0)) - 300) / 4500, 0, 1))
        risk_score = float(np.clip(0.72 * probability + geo_component + temporal_component + rate_component, 0, 1))
        anomaly = probability >= threshold or risk_score >= 0.60
        if not anomaly:
            severity = "NORMAL"
        elif risk_score >= 0.85:
            severity = "HIGH"
        elif risk_score >= 0.60:
            severity = "MEDIUM"
        else:
            severity = "LOW"
        return {
            "attack_probability": probability, "adaptive_threshold": threshold,
            "risk_score": risk_score, "anomaly_detected": bool(anomaly),
            "severity": severity, "selected_features": ", ".join(self.selected_features)
        }

    def retrain(self, recent_records, fallback_samples=1200):
        frame = pd.DataFrame(recent_records)
        if len(frame) < 100 or "label" not in frame:
            frame = make_training_data(fallback_samples, self.seed + self.training_count)
        return self.fit(frame)
