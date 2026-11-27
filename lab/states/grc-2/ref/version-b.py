def root_pods():
    items = oc_json("get", "deployments", "-n", "grc2-workloads")["items"]
    risky = [d for d in items if not (d["spec"]["template"]["spec"].get("securityContext", {}).get("runAsNonRoot") is True or any(c.get("securityContext", {}).get("runAsNonRoot") is True for c in d["spec"]["template"]["spec"]["containers"]))]
    return {"total": len(items), "without_non_root": len(risky), "names": sorted(d["metadata"]["name"] for d in risky)}
