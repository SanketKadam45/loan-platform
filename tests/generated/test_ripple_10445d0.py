import math
import pytest
import credit
import loans
import etl
import statements
import cards


def test_gen_standard_credit_limit_is_10000():
    customer = {"id": 1, "tier": "standard"}
    assert credit.get_credit_limit(customer) == 10000


def test_gen_standard_limit_request_boundary():
    customer = {"id": 1, "tier": "standard"}
    assert credit.validate_limit_request(customer, 10000) is True
    assert credit.validate_limit_request(customer, 10001) is False
    assert credit.validate_limit_request(customer, 7500) is True


def test_gen_monthly_rate_uses_nine_percent():
    assert math.isclose(loans.monthly_rate(), 0.09 / 12, rel_tol=1e-9)


def test_gen_emi_uses_nine_percent_base_rate():
    principal = 12000
    months = 12
    r = 0.09 / 12
    expected = principal * r * (1 + r) ** months / ((1 + r) ** months - 1)
    assert math.isclose(loans.calculate_emi(principal, months), expected, rel_tol=1e-9)


def test_gen_etl_reads_credit_limit_v2():
    row = {"CUST_ID": 7, "TIER": "premium", "CREDIT_LIMIT_V2": 12000}
    result = etl.load_customer_row(row)
    assert result["id"] == 7
    assert result["custom_limit"] == 12000


def test_gen_statement_and_card_reflect_new_limit():
    customer = {"id": 3, "tier": "standard"}
    stmt = statements.monthly_statement(customer, 4000)
    assert stmt["limit"] == 10000
    assert stmt["available"] == 6000
    assert cards.issue_card(customer)["card_limit"] == 10000
