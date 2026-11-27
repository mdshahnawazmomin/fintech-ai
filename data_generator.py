import random
from datetime import datetime, timedelta, timezone


MERCHANT_CATEGORIES = ["retail", "travel", "crypto", "gaming", "grocery", "transfer", "luxury"]
COUNTRIES = ["US", "GB", "CA", "DE", "IN", "SG", "AE"]


def synthetic_transactions(count: int = 25) -> list[dict]:
    rng = random.Random(2026)
    now = datetime.now(timezone.utc)
    records = []
    for index in range(count):
        risky = rng.random() < 0.22
        category = rng.choice(["crypto", "gaming", "transfer", "luxury"]) if risky else rng.choice(MERCHANT_CATEGORIES)
        customer_country = rng.choice(COUNTRIES)
        country = rng.choice(["RU", "NG", "BR", "US", "GB"]) if risky and rng.random() < 0.55 else customer_country
        amount = round(rng.uniform(800, 18000) if risky else rng.uniform(12, 950), 2)
        records.append({
            "transaction_id": f"TX-{100000 + index}",
            "customer_id": f"CUST-{rng.randint(1000, 9999)}",
            "amount": amount,
            "merchant_category": category,
            "country": country,
            "customer_country": customer_country,
            "hour": rng.choice([1, 2, 3, 23]) if risky else rng.randint(7, 22),
            "device_change": risky if rng.random() < 0.8 else False,
            "account_age_days": rng.randint(1, 45) if risky else rng.randint(90, 3650),
            "failed_attempts": rng.randint(3, 8) if risky else rng.randint(0, 2),
            "channel": rng.choice(["mobile", "web", "card"]),
            "timestamp": (now - timedelta(minutes=index * 7)).isoformat(),
        })
    return records
