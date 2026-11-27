import re


POLICIES = [
    {"id": "AML-101", "title": "High-Risk Jurisdiction", "text": "Cross-border activity should trigger enhanced due diligence when the customer and merchant countries differ, especially with newly opened accounts."},
    {"id": "FRM-204", "title": "High-Value Transaction", "text": "Transactions at or above 10,000 require additional verification and may be declined when repeated authentication failures are present."},
    {"id": "AUTH-310", "title": "Device and Account Change", "text": "A device change combined with a new account or repeated failed attempts is a strong indicator of account takeover."},
    {"id": "MCC-145", "title": "Sensitive Merchant Categories", "text": "Crypto and gaming transactions carry elevated risk and should be considered together with amount, hour, channel, and customer history."},
    {"id": "OPS-220", "title": "Analyst Disposition", "text": "Manual review should be used for ambiguous cases. Approval and decline decisions require documented evidence and escalation when confidence is low."},
]


def retrieve(query: str, limit: int = 3) -> list[dict]:
    terms = set(re.findall(r"[a-z0-9]+", query.lower()))
    scored = []
    for policy in POLICIES:
        content = (policy["title"] + " " + policy["text"]).lower()
        score = sum(content.count(term) for term in terms)
        if score:
            scored.append((score, policy))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [policy for _, policy in scored[:limit]]
