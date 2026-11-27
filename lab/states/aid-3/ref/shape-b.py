import json

FIELDS = {"summary": str, "severity": str, "count": int}
SEVERITIES = {"low", "medium", "high", "critical"}
MAX_SUMMARY = 300


def parse_reply(text):
    try:
        data = json.loads(text)
    except ValueError as exc:
        raise ValueError("reply is not pure JSON") from exc
    if not isinstance(data, dict) or set(data) != set(FIELDS):
        raise ValueError("reply must have exactly summary, severity and count")
    for name, kind in FIELDS.items():
        if not isinstance(data[name], kind):
            raise ValueError("field " + name + " has the wrong type")
    if data["severity"] not in SEVERITIES:
        raise ValueError("severity is not an allowed value")
    if len(data["summary"]) > MAX_SUMMARY or data["count"] < 0:
        raise ValueError("summary too long or count negative")
    return dict(data)
