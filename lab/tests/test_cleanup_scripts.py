"""Tests for leak-cleanup.sh and tf-lock.sh against fake aws and terraform commands (no AWS)."""
from __future__ import annotations

import os
import shutil
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[2] / "terraform" / "scripts"
GUARD = Path(__file__).resolve().parents[2] / "terraform" / "guard"
LEAK = SCRIPTS / "leak-cleanup.sh"
TFLOCK = SCRIPTS / "tf-lock.sh"
VPC = "vpc-0abc123"
CLUSTER_TAG = "kubernetes.io/cluster/lab-x1"
LOCK_ID = "11111111-2222-3333-4444-555555555555"



def _find_bash() -> str | None:
    """Git Bash on Windows: the first 'bash' on PATH there can be WSL, which cannot read C:/ paths."""
    for candidate in ("C:/Program Files/Git/usr/bin/bash.exe", "C:/Program Files/Git/bin/bash.exe"):
        if Path(candidate).exists():
            return candidate
    return shutil.which("bash")


BASH = _find_bash()
pytestmark = pytest.mark.skipif(BASH is None, reason="bash not available")

# Fake aws. Resources live as files under $STATE; a delete or terminate empties the file, unless
# $NO_DELETE is set (a resource that cannot be removed). Every call is logged to $LOG.
FAKE_AWS = r"""#!/usr/bin/env bash
echo "$*" >> "$LOG"
show() { [ -s "$STATE/$1" ] && cat "$STATE/$1" || true; }
drop() { [ -n "${NO_DELETE:-}" ] || : > "$STATE/$1"; }
case "$1 $2" in
  "ec2 describe-instances")
    case "$*" in *starts_with*) echo "$CLUSTER_TAG" ;; *) show instances ;; esac ;;
  "ec2 describe-security-groups")
    case "$*" in *starts_with*) echo "$CLUSTER_TAG" ;; *) show groups ;; esac ;;
  "ec2 describe-volumes") show volumes ;;
  "elbv2 describe-load-balancers") show lbs ;;
  "elb describe-load-balancers") show classic ;;
  "ec2 terminate-instances") drop instances ;;
  "elbv2 delete-load-balancer") drop lbs ;;
  "elb delete-load-balancer") drop classic ;;
  "ec2 delete-volume") drop volumes ;;
  "ec2 delete-security-group") drop groups ;;
esac
exit 0
"""

# Fake terraform. The first apply fails with a state lock error whose Created time is $LOCK_CREATED;
# force-unlock succeeds and makes the next apply pass.
FAKE_TERRAFORM = r"""#!/usr/bin/env bash
echo "$*" >> "$LOG"
case "$1" in
  force-unlock) : > "$STATE/unlocked"; exit 0 ;;
  apply)
    if [ -n "${LOCK_CREATED:-}" ] && [ ! -e "$STATE/unlocked" ]; then
      cat >&2 <<EOT
Error: Error acquiring the state lock

Lock Info:
  ID:        $LOCK_ID
  Path:      bucket/key
  Operation: OperationTypeApply
  Created:   $LOCK_CREATED
EOT
      exit 1
    fi
    echo "applied" ;;
esac
exit 0
"""


def _fake_bin(tmp_path: Path) -> Path:
    bindir = tmp_path / "bin"
    bindir.mkdir()
    for name, body in (("aws", FAKE_AWS), ("terraform", FAKE_TERRAFORM)):
        path = bindir / name
        path.write_bytes(body.encode("ascii"))
        path.chmod(0o755)
    return bindir


def _run(tmp_path: Path, argv: list[str], **extra: str) -> tuple[subprocess.CompletedProcess[str], list[str]]:
    state = tmp_path / "state"
    state.mkdir(exist_ok=True)
    log = tmp_path / "calls.log"
    log.touch()
    bindir = tmp_path / "bin"
    if not bindir.exists():
        _fake_bin(tmp_path)
    env = {
        **os.environ,
        "PATH": f"{bindir}{os.pathsep}{os.environ['PATH']}",
        "STATE": state.as_posix(), "LOG": log.as_posix(), "CLUSTER_TAG": CLUSTER_TAG,
        "LOCK_ID": LOCK_ID, "LAB_POLL_SECONDS": "0", **extra,
    }
    done = subprocess.run(argv, env=env, capture_output=True, text=True, check=False, timeout=60)
    return done, log.read_text().splitlines()


def _seed(tmp_path: Path, **resources: str) -> None:
    state = tmp_path / "state"
    state.mkdir(exist_ok=True)
    for name, value in resources.items():
        (state / name).write_text(value + "\n")


def _lock_time(minutes_ago: int) -> str:
    when = datetime.now(timezone.utc) - timedelta(minutes=minutes_ago)
    return when.strftime("%Y-%m-%d %H:%M:%S.123456 +0000 UTC")


def _tf_run(tmp_path: Path, **extra: str) -> tuple[subprocess.CompletedProcess[str], list[str]]:
    script = f'. "{TFLOCK.as_posix()}"; tf_run apply -input=false -auto-approve'
    return _run(tmp_path, [str(BASH), "-c", script], **extra)


@pytest.mark.parametrize("script", [LEAK, TFLOCK, SCRIPTS / "sweep.sh", SCRIPTS / "lab-install.sh"])
def test_scripts_have_valid_syntax(script: Path) -> None:
    assert subprocess.run([str(BASH), "-n", str(script)], capture_output=True, check=False).returncode == 0


# ---- leak-cleanup.sh ----
def test_leak_cleanup_removes_everything_and_exits_zero(tmp_path: Path) -> None:
    _seed(tmp_path, instances="i-aaa", lbs="arn:lb1", classic="ing", volumes="vol-1", groups="sg-1")
    done, calls = _run(tmp_path, [str(BASH), str(LEAK), VPC, "i-bastion"], LEAK_WAIT_SECONDS="30")
    assert done.returncode == 0, done.stderr
    for verb in ("terminate-instances", "delete-load-balancer", "delete-volume", "delete-security-group"):
        assert any(verb in c for c in calls), verb
    assert any(c.startswith("elb delete-load-balancer") for c in calls)


def test_leak_cleanup_does_nothing_when_vpc_is_clean(tmp_path: Path) -> None:
    done, calls = _run(tmp_path, [str(BASH), str(LEAK), VPC], LEAK_WAIT_SECONDS="30")
    assert done.returncode == 0
    assert not [c for c in calls if " delete-" in c or "terminate" in c]


def test_leak_cleanup_exits_5_when_a_resource_cannot_be_removed(tmp_path: Path) -> None:
    _seed(tmp_path, volumes="vol-1")
    done, _ = _run(tmp_path, [str(BASH), str(LEAK), VPC], LEAK_WAIT_SECONDS="0", NO_DELETE="1")
    assert done.returncode == 5
    assert "vol-1" in done.stderr and "must not run" in done.stderr


def test_leak_cleanup_only_matches_volumes_by_this_clusters_tag(tmp_path: Path) -> None:
    _seed(tmp_path, volumes="vol-1")
    _, calls = _run(tmp_path, [str(BASH), str(LEAK), VPC], LEAK_WAIT_SECONDS="30")
    volume_queries = [c for c in calls if c.startswith("ec2 describe-volumes")]
    assert volume_queries and all(f"Values={CLUSTER_TAG}" in c for c in volume_queries)


@pytest.mark.parametrize("bad", ["", "not-a-vpc", "vpc-1; rm -rf /"])
def test_leak_cleanup_rejects_bad_vpc_id(tmp_path: Path, bad: str) -> None:
    done, calls = _run(tmp_path, [str(BASH), str(LEAK), bad])
    assert done.returncode == 2
    assert calls == []


# ---- tf-lock.sh ----
def test_tf_run_passes_through_when_there_is_no_lock(tmp_path: Path) -> None:
    done, calls = _tf_run(tmp_path)
    assert done.returncode == 0 and not any(c.startswith("force-unlock") for c in calls)
    assert any("-lock-timeout=" in c for c in calls)


def test_tf_run_clears_a_stale_lock_and_retries_once(tmp_path: Path) -> None:
    done, calls = _tf_run(tmp_path, LOCK_CREATED=_lock_time(300))
    assert done.returncode == 0, done.stderr
    assert f"force-unlock -force {LOCK_ID}" in calls
    assert len([c for c in calls if c.startswith("apply")]) == 2


def test_tf_run_leaves_a_recent_lock_alone(tmp_path: Path) -> None:
    done, calls = _tf_run(tmp_path, LOCK_CREATED=_lock_time(5))
    assert done.returncode != 0
    assert not any(c.startswith("force-unlock") for c in calls)
    assert "Not clearing it" in done.stderr


def test_tf_run_respects_stale_lock_threshold(tmp_path: Path) -> None:
    done, calls = _tf_run(tmp_path, LOCK_CREATED=_lock_time(30), STALE_LOCK_MIN="10")
    assert done.returncode == 0
    assert f"force-unlock -force {LOCK_ID}" in calls


def test_tf_run_does_not_unlock_an_unreadable_lock(tmp_path: Path) -> None:
    done, calls = _tf_run(tmp_path, LOCK_CREATED="not a date")
    assert done.returncode != 0
    assert not any(c.startswith("force-unlock") for c in calls)


# ---- wiring ----
def test_guard_and_sweep_use_tf_run_not_raw_terraform_changes() -> None:
    buildspec = (GUARD / "buildspec.yml").read_text()
    assert ". scripts/tf-lock.sh" in buildspec
    assert "terraform apply" not in buildspec
    sweep = (SCRIPTS / "sweep.sh").read_text()
    assert "tf-lock.sh" in sweep and "tf_run destroy" in sweep and "terraform destroy -input" not in sweep
    assert "clean_leftovers" in sweep


def test_lab_install_leak_check_calls_cleanup_script() -> None:
    script = (SCRIPTS / "lab-install.sh").read_text()
    assert "leak-cleanup.sh" in script
    assert "destroy-failed*)" in script and "fail 6" not in script
