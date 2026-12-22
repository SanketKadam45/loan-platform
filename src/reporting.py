from loans import amortization_schedule


def regulatory_report(principal, months):
    schedule = amortization_schedule(principal, months)
    return {"total_payable": sum(schedule)}