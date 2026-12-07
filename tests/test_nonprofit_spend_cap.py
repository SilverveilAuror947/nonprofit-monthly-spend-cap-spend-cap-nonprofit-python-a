from src.nonprofit_spend_cap import WorkloadRequest, decide_monthly_spend


def test_receipts_are_rejected_before_the_monthly_cap_is_crossed():
    decision = decide_monthly_spend(
        current_month_usd=48.00,
        monthly_cap_usd=50.00,
        request=WorkloadRequest("donor_receipts", 3.25),
    )

    assert decision.allowed is False
    assert decision.projected_total_usd == 51.25
    assert decision.reason == "monthly hard cap would be exceeded"
