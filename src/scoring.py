from credit import get_credit_limit


def utilization_ratio(customer, balance):
    return balance / get_credit_limit(customer)


def credit_score_adjustment(customer, balance):
    if utilization_ratio(customer, balance) > 0.8:
        return -20
    return 0