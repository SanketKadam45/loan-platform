import math
import pytest
import config
import credit
import etl
import loans
import reporting
import statements


def test_gen_standard_credit_limit_is_10000():
    customer = {"id": 1, "tier": "standard"}
    assert credit.get_credit_limit(customer) == 10000


def test_gen_validate_limit_request_boundary():
    customer = {"id": 1, "tier": "standard"}
    assert credit.validate_limit_request(customer, 10000) is True
    assert credit.validate_limit_request(customer, 10001) is False
    assert credit.validate_limit_request(customer, 7500) is True


def test_gen_base_rate_is_nine_percent():
    assert config.BASE_INTEREST_RATE == 9.0
    assert loans.monthly_rate() == pytest.approx(0.09 / 12)


def test_gen_emi_uses_nine_percent():
    principal = 100000
    months = 12
    r = 0.09 / 12
    expected = principal * r * (1 + r) ** months / ((1 + r) ** months - 1)
    assert loans.calculate_emi(principal, months) == pytest.approx(expected)


def test_gen_etl_reads_credit_limit_v2():
    row = {"CUST_ID": 7, "TIER": "premium", "CREDIT_LIMIT_V2": 12345}
    result = etl.load_customer_row(row)
    assert result["id"] == 7
    assert result["custom_limit"] == 12345


def test_gen_statement_available_uses_new_limit():
    customer = {"id": 1, "tier": "standard"}
    stmt = statements.monthly_statement(customer, 2500)
    assert stmt["limit"] == 10000
    assert stmt["available"] == 7500
