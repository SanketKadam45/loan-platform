from credit import get_credit_limit


def available_balance(customer, balance):
    return get_credit_limit(customer) - balance


def monthly_statement(customer, balance):
    return {
        "limit": get_credit_limit(customer),
        "available": available_balance(customer, balance),
    }