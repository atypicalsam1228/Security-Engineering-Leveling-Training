"""Tests a picked compare function without a cluster. Usage: check_compare.py FILE
Prints true when all three known answers are exactly right and false otherwise."""
import sys

scope = {}
exec(open(sys.argv[1]).read(), scope)
compare = scope["compare"]

base = {"deployment/a": {"images": ["x:1"]}, "rolebinding/b": {"role": "view"}, "networkpolicy/c": {}}
now = {"deployment/a": {"images": ["x:2"]}, "rolebinding/d": {"role": "edit"}, "networkpolicy/c": {}}
without_b = {"deployment/a": {"images": ["x:1"]}, "networkpolicy/c": {}}

answers = [
    compare(base, now) == {"drift": True, "added": ["rolebinding/d"], "removed": ["rolebinding/b"], "changed": ["deployment/a"]},
    compare(base, base) == {"drift": False, "added": [], "removed": [], "changed": []},
    compare(base, without_b) == {"drift": True, "added": [], "removed": ["rolebinding/b"], "changed": []},
]
print(str(all(answers)).lower())
