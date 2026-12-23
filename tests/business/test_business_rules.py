"""Immutable business tests. They encode the business rules (BR-xxx), not the current
configured values, so they stay valid when a BA changes a number.
The Ripple pipeline reads these but must never modify them."""
import pytest

import cards
import config
import credit
import loans
import onboarding
import reporting
import statements

STANDARD = {"id": "c1", "tier": "standard"}


def test_br004_minimum_applicant_age_is_18():
    assert onboarding.is_eligible_applicant(18)
    assert not onboarding.is_eligible_applicant(17)


def test_br001_standard_limit_stays_within_tier_cap():
    # Standard customers are capped at 5000 unless the credit committee approves more.
    assert credit.get_credit_limit(STANDARD) <= 5000


def test_br001_requests_above_the_limit_are_rejected():
    limit = credit.get_credit_limit(STANDARD)
    assert credit.validate_limit_request(STANDARD, limit)
    assert not credit.validate_limit_request(STANDARD, limit + 1)


def test_br003_available_balance_is_limit_minus_balance():
    assert statements.available_balance(STANDARD, 1000) == credit.get_credit_limit(STANDARD) - 1000


def test_br003_issued_card_limit_matches_credit_limit():
    assert cards.issue_card(STANDARD)["card_limit"] == credit.get_credit_limit(STANDARD)


def test_br006_base_rate_stays_under_effective_rate_ceiling():
    assert config.BASE_INTEREST_RATE <= 24


def test_br007_total_payable_exceeds_principal():
    assert loans.calculate_emi(100_000, 12) * 12 > 100_000
    assert reporting.regulatory_report(100_000, 12)["total_payable"] > 100_000


def test_br008_tenure_over_60_months_is_rejected():
    with pytest.raises(ValueError):
        loans.calculate_emi(100_000, 61)
    assert loans.calculate_emi(100_000, 60) > 0