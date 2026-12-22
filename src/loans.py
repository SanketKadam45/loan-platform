from config import BASE_INTEREST_RATE, MAX_TENURE_MONTHS


def monthly_rate():
    return BASE_INTEREST_RATE / 12 / 100


def calculate_emi(principal, months):
    if months > MAX_TENURE_MONTHS:
        raise ValueError("tenure too long")
    r = monthly_rate()
    return principal * r * (1 + r) ** months / ((1 + r) ** months - 1)


def amortization_schedule(principal, months):
    emi = calculate_emi(principal, months)
    return [emi] * months