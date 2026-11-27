    if "exploited" in rule and finding["exploited"] != rule["exploited"]:
        return False
    if age_days <= rule.get("min_age_days", -1):
        return False
    return rule.get("exposure", exposure) == exposure
