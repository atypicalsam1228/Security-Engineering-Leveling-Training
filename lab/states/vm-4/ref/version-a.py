"""Decision rules: a priority tier and an action for one finding on one workload."""

SERIOUS = ("CRITICAL", "HIGH")


def tier(finding, workload):
    if finding["exploited"]:
        return "P1" if workload["running"] else "P3"
    serious = finding["severity"] in SERIOUS
    if not workload["running"]:
        return "P4"
    if serious and workload["exposed"]:
        return "P1"
    if serious and workload["critical"]:
        return "P2"
    return "P3"


def action(finding, workload):
    if not workload["running"] and not finding["exploited"]:
        return "suppress"
    return "fix" if finding["fix"] else "exception"
