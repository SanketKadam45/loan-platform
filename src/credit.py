from config import STANDARD_CREDIT_LIMIT


def get_credit_limit(customer):
    if customer["tier"] == "standard":
        return STANDARD_CREDIT_LIMIT
    return customer.get("custom_limit", STANDARD_CREDIT_LIMIT)


def validate_limit_request(customer, requested):
    return requested <= get_credit_limit(customer)