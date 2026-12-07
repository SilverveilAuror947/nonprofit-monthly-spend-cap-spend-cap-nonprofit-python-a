"""Admission decision and live calls for a nonprofit monthly spend ceiling."""

from dataclasses import dataclass
import os
from typing import Literal

Workload = Literal["donor_receipts", "volunteer_reminders", "campaign_reporting"]


@dataclass(frozen=True)
class WorkloadRequest:
    workload: Workload
    projected_usd: float


@dataclass(frozen=True)
class MonthlyDecision:
    allowed: bool
    projected_total_usd: float
    reason: str


def decide_monthly_spend(
    current_month_usd: float,
    monthly_cap_usd: float,
    request: WorkloadRequest,
) -> MonthlyDecision:
    projected = round(current_month_usd + request.projected_usd, 2)
    if projected > monthly_cap_usd:
        return MonthlyDecision(False, projected, "monthly hard cap would be exceeded")
    return MonthlyDecision(True, projected, "within monthly hard cap")


def configure_account_budget(api_key: str, monthly_cap_usd: float) -> dict:
    """Set the account ceiling using the same credential that will spend it."""
    import json
    from urllib.request import Request, urlopen

    body = json.dumps(
        {
            "hard_cap_usd": monthly_cap_usd,
            "period": "monthly",
        }
    ).encode("utf-8")
    request = Request(
        "https://api.infrai.cc/v1/account/budget/set",
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="PUT",
    )
    with urlopen(request) as response:
        envelope = json.loads(response.read().decode("utf-8"))
    if not envelope.get("ok"):
        raise RuntimeError(envelope.get("error", "budget request failed"))
    return envelope["data"]


def campaign_report(api_key: str, request: WorkloadRequest) -> str:
    from openai import OpenAI

    client = OpenAI(api_key=api_key, base_url="https://api.infrai.cc/v1")
    response = client.chat.completions.create(
        model="auto",
        messages=[
            {
                "role": "user",
                "content": f"Summarize the nonprofit workload {request.workload} in one sentence.",
            }
        ],
    )
    return response.choices[0].message.content or ""


def main() -> None:
    api_key = os.environ["INFRAI_API_KEY"]
    request = WorkloadRequest("campaign_reporting", 8.50)
    decision = decide_monthly_spend(31.00, 50.00, request)
    print(decision)
    if not decision.allowed:
        return
    configure_account_budget(api_key, 50.00)
    print(campaign_report(api_key, request))


if __name__ == "__main__":
    main()
