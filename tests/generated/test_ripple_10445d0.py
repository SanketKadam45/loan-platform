import math
import pytest

from credit import get_credit_limit, validate_limit_request
from loans import calculate_emi
from etl import load_customer_row
from statements import monthly_statement
from reporting import regulatory_report


def _expected_emi(principal, months, annual_pct=9.0):
    r = annual_pct / 12 / 100
    return principal * r * (1 + r) ** months / ((1 + r) ** months - 1)


def test_gen_standard_credit_limit_is_10000():
    customer = {"id": 1, "tier": "standard"}
    assert get_credit_limit(customer) == 10000


def test_gen_standard_limit_request_boundary():
    customer = {"id": 1, "tier": "standard"}
    assert validate_limit_request(customer, 10000) is True
    assert validate_limit_request(customer, 7500) is True
    assert validate_limit_request(customer, 10001) is False


def test_gen_emi_uses_9_percent_rate():
    assert calculate_emi(100000, 12) == pytest.approx(_expected_emi(100000, 12, 9.0))


def test_gen_etl_maps_credit_limit_v2():
    row = {"CUST_ID": 7, "TIER": "standard", "CREDIT_LIMIT_V2": 7000}
    result = load_customer_row(row)
    assert result["id"] == 7
    assert result["custom_limit"] == 7000


def test_gen_statement_reflects_new_limit():
    customer = {"id": 1, "tier": "standard"}
    stmt = monthly_statement(customer, 2500)
    assert stmt["limit"] == 10000
    assert stmt["available"] == 7500


def test_gen_regulatory_report_uses_9_percent_rate():
    report = regulatory_report(50000, 24)
    assert report["total_payable"] == pytest.approx(_expected_emi(50000, 24, 9.0) * 24)
