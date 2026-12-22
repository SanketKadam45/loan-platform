from credit import get_credit_limit


def issue_card(customer):
    limit = get_credit_limit(customer)
    return {"customer": customer["id"], "card_limit": limit}