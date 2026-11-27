import numpy as np
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline

from data_generator import MERCHANT_CATEGORIES


CATEGORIES = ["retail", "travel", "crypto", "gaming", "grocery", "transfer", "luxury"]
COUNTRIES = ["US", "GB", "CA", "DE", "IN", "SG", "AE", "RU", "NG", "BR"]
CHANNELS = ["card", "mobile", "web", "atm"]
FEATURE_NAMES = [
    "amount", "merchant_category", "country", "customer_country", "hour",
    "device_change", "account_age_days", "failed_attempts", "channel",
]


class FraudRiskEngine:
    def __init__(self) -> None:
        rng = np.random.default_rng(42)
        count = 8000
        merchant = rng.choice(CATEGORIES, count)
        country = rng.choice(COUNTRIES, count)
        customer_country = rng.choice(COUNTRIES[:7], count)
        channel = rng.choice(CHANNELS, count)
        amount = rng.lognormal(mean=5.3, sigma=1.0, size=count)
        hour = rng.integers(0, 24, count)
        device_change = rng.random(count) < 0.12
        account_age = rng.integers(1, 3650, count)
        failed_attempts = rng.integers(0, 9, count)

        risk = (
            (amount > 5000).astype(int)
            + (np.isin(merchant, ["crypto", "gaming", "transfer", "luxury"])).astype(int)
            + (country != customer_country).astype(int)
            + ((hour < 5) | (hour > 22)).astype(int)
            + device_change.astype(int)
            + (account_age < 90).astype(int)
            + (failed_attempts >= 3).astype(int)
        )
        labels = (risk >= 4).astype(int)
        labels[rng.random(count) < 0.04] = 1

        data = {
            "amount": amount,
            "merchant_category": merchant,
            "country": country,
            "customer_country": customer_country,
            "hour": hour,
            "device_change": device_change,
            "account_age_days": account_age,
            "failed_attempts": failed_attempts,
            "channel": channel,
        }
        import pandas as pd

        frame = pd.DataFrame(data)
        categorical = ["merchant_category", "country", "customer_country", "channel"]
        numeric = [name for name in FEATURE_NAMES if name not in categorical]
        preprocessor = ColumnTransformer([
            ("numeric", StandardScaler(), numeric),
            ("categorical", OneHotEncoder(handle_unknown="ignore"), categorical),
        ])
        self.model = Pipeline([
            ("preprocessor", preprocessor),
            ("classifier", RandomForestClassifier(n_estimators=80, random_state=42, class_weight="balanced")),
        ])
        self.model.fit(frame, labels)
        self.anomaly_model = IsolationForest(contamination=0.08, random_state=42)
        self.anomaly_model.fit(preprocessor.fit_transform(frame))

    def score(self, transaction: dict) -> dict:
        import pandas as pd

        frame = pd.DataFrame([{name: transaction.get(name) for name in FEATURE_NAMES}])
        probability = float(self.model.predict_proba(frame)[0][1])

        rules = []
        amount = float(transaction["amount"])
        if amount >= 10_000:
            rules.append("Critical amount threshold exceeded")
        elif amount >= 5_000:
            rules.append("High-value transaction")
        if transaction["merchant_category"] in {"crypto", "gaming"}:
            rules.append("Higher-risk merchant category")
        if transaction["country"] != transaction["customer_country"]:
            rules.append("Cross-border transaction")
        if transaction["device_change"]:
            rules.append("Recent device change")
        if transaction["account_age_days"] < 90:
            rules.append("New customer account")
        if transaction["failed_attempts"] >= 3:
            rules.append("Multiple failed authentication attempts")
        if transaction["hour"] <= 5 or transaction["hour"] >= 23:
            rules.append("Unusual transaction hour")

        hard_block = amount >= 10_000 and transaction["failed_attempts"] >= 3
        review = not hard_block and (probability >= 0.70 or len(rules) >= 4)
        if hard_block:
            decision = "DECLINE"
        elif review:
            decision = "MANUAL_REVIEW"
        else:
            decision = "APPROVE"
        score = round(max(0.0, min(1.0, probability)) * 100, 1)
        return {
            "fraud_score": score,
            "decision": decision,
            "model_probability": round(probability, 4),
            "triggered_rules": rules,
        }
