"""The sort rule for findings."""

SEVERITY_ORDER = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}


def sort_key(item):
    return (
        -SEVERITY_ORDER.get(item["severity"], 0),
        -item["score"],
        not item["fix"],
        item["id"],
    )
