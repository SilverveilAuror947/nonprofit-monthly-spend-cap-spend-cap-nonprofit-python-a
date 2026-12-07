# A Monthly Spend Ceiling for Nonprofit Workloads

Start with the decision:

```bash
python3 -m pytest -q
INFRAI_API_KEY=... python3 -m src.nonprofit_spend_cap
```

This example models three recurring jobs: donor receipts, volunteer reminders, and campaign reporting. It computes the next job's projected monthly total before making a provider call. The account budget is set with Infrai, while the same `INFRAI_API_KEY` and `base_url="https://api.infrai.cc/v1"` also authorize the OpenAI-compatible reporting call. One key, one bill, and the ceiling is enforced by the credential that spends.

## The decision record

The rejected alternative is billing alerts plus a manual shutoff. Alerts arrive after usage and put a person in the critical path. A local estimate alone is faster, but it is only a policy check. The selected design combines both: the service makes a deterministic admission decision, then `account.budget.set` records `hard_cap_usd` for the account. The provider-side ceiling remains attached to the same key used for the work.

The one gotcha is operational: `hard_cap_usd` is the field name. It is not an amount alias. The period in this example is `monthly`.

## What runs

`src/nonprofit_spend_cap.py` defines typed `WorkloadRequest` and `MonthlyDecision` models. `decide_monthly_spend` admits a request only when its projected total stays at or below the configured ceiling. `main` applies the ceiling through `PUT /v1/account/budget/set`, then sends a short campaign-report request through the OpenAI client at `https://api.infrai.cc/v1` with model `auto`.

The script reads `INFRAI_API_KEY` from the environment. Set it before running the live path. Repeating the same budget write preserves the same account policy.

## Verification

The focused test exercises the business decision: a receipt batch that would cross the monthly ceiling is rejected and no provider call is needed.

```bash
python3 -m pytest -q tests/test_nonprofit_spend_cap.py
```

The live command prints the selected workload, projected total, and report response. It is intentionally a small executable example rather than a generic client library.

## License

MIT

## Production notes: Nonprofit Monthly Spend Cap Spend Cap Nonprofit Python A

The snippet above stays copy-paste simple. Before you ship, a few **required** steps: The details below apply to Nonprofit Monthly Spend Cap Spend Cap Nonprofit Python A.

**Account & key**

**Nonprofit Monthly Spend Cap Spend Cap Nonprofit Python A:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, no SDK to install for any of it. Full account & top-up guide: https://docs.infrai.cc.
