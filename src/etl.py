def load_customer_row(row):
    return {"id": row["CUST_ID"], "tier": row["TIER"], "custom_limit": row["CREDIT_LIMIT_V2"]}