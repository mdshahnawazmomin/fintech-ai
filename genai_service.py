import os

from openai import AsyncOpenAI


def fallback_explanation(transaction: dict, risk: dict, policies: list[dict]) -> str:
    rules = "; ".join(risk["triggered_rules"]) if risk["triggered_rules"] else "No material rule triggered"
    sources = ", ".join(policy["id"] for policy in policies)
    return (
        f"The {risk['decision'].replace('_', ' ').lower()} recommendation is based on a "
        f"{risk['fraud_score']:.1f}/100 fraud score. "
        f"{rules}. The transaction is ${transaction['amount']:,.2f} in {transaction['merchant_category']} "
        f"from {transaction['country']}. Relevant policy references: {sources}. "
        "The analyst should verify identity and device evidence before final disposition."
    )


async def explain(transaction: dict, risk: dict, policies: list[dict]) -> str:
    openai_key = os.getenv("OPENAI_API_KEY")
    gemini_key = os.getenv("GEMINI_API_KEY")
    if not openai_key and not gemini_key:
        return fallback_explanation(transaction, risk, policies)

    if gemini_key:
        client = AsyncOpenAI(api_key=gemini_key, base_url="https://generativelanguage.googleapis.com/v1beta/openai/")
        model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    else:
        client = AsyncOpenAI(api_key=openai_key)
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    policy_text = "\n".join(f"{p['id']}: {p['text']}" for p in policies)
    prompt = (
        "You are an explainable financial fraud analyst. Use the evidence and policies below. "
        "Do not invent facts. Give 4 concise sentences and include an analyst action.\n"
        f"Transaction: {transaction}\nRisk result: {risk}\nPolicies:\n{policy_text}"
    )
    try:
        response = await client.chat.completions.create(
            model=model,
            temperature=0.2,
            messages=[{"role": "system", "content": "Produce accurate, concise financial risk explanations."},
                      {"role": "user", "content": prompt}],
        )
        return response.choices[0].message.content or fallback_explanation(transaction, risk, policies)
    except Exception:
        return fallback_explanation(transaction, risk, policies)
