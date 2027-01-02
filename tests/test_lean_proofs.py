"""Automated Lean 4 formal verification test suite for mathematics/lean/.

Checks:
  1. Zero forbidden escape hatches (`sorry`, `admit`, `axiom `, `unsafe `, `implemented_by`, `native_decide`)
     across every `.lean` source file in `mathematics/lean/`.
  2. Clean `lake build` compilation of all theorem modules in `EmergenceProofs`.
  3. `#print axioms` audit via `lake env lean CheckAxioms.lean` verifying every checked theorem
     relies solely on standard Lean 4 kernel axioms (`propext`, `Classical.choice`, `Quot.sound`)
     with zero `sorryAx` or custom axioms.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LEAN_DIR = ROOT / "mathematics" / "lean"
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def _find_lake() -> str | None:
    found = shutil.which("lake")
    if found:
        return found
    for candidate in (
        Path.home() / ".elan" / "bin" / "lake.exe",
        Path.home() / ".elan" / "bin" / "lake",
    ):
        if candidate.exists():
            return str(candidate)
    return None


def test_lean_sources_have_no_sorry_or_custom_axioms() -> None:
    lean_files = sorted(p for p in LEAN_DIR.rglob("*.lean") if ".lake" not in p.parts)
    assert len(lean_files) >= 5, f"Expected >=5 Lean files in {LEAN_DIR}, found {len(lean_files)}"
    forbidden_patterns = [
        (r"\bsorry\b", "sorry"),
        (r"\badmit\b", "admit"),
        (r"^\s*axiom\b", "custom axiom"),
        (r"\bunsafe\b", "unsafe"),
        (r"\bimplemented_by\b", "implemented_by"),
        (r"\bnative_decide\b", "native_decide"),
    ]
    for path in lean_files:
        raw = path.read_text(encoding="utf-8")
        # Strip block comments /- ... -/ and line comments -- ...
        cleaned = re.sub(r"/-.*?-/", "", raw, flags=re.S)
        cleaned = re.sub(r"--[^\n]*", "", cleaned)
        for pat, label in forbidden_patterns:
            m = re.search(pat, cleaned, flags=re.M)
            assert m is None, f"Forbidden {label!r} found in {path.relative_to(ROOT)}"


def test_lean_lake_build_and_axiom_audit() -> None:
    lake = _find_lake()
    if lake is None:
        pytest.skip("Lean 4 (lake/elan) is not installed on this machine")

    env = os.environ.copy()
    elan_bin = str(Path(lake).parent)
    env["PATH"] = elan_bin + os.pathsep + env.get("PATH", "")

    build_res = subprocess.run(
        [lake, "build"],
        cwd=LEAN_DIR,
        env=env,
        capture_output=True,
        text=True,
        timeout=600,
    )
    assert build_res.returncode == 0, f"lake build failed:\n{build_res.stdout}\n{build_res.stderr}"
    assert "sorry" not in (build_res.stdout + build_res.stderr).lower()

    ax_res = subprocess.run(
        [lake, "env", "lean", "CheckAxioms.lean"],
        cwd=LEAN_DIR,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert ax_res.returncode == 0, f"CheckAxioms.lean failed:\n{ax_res.stdout}\n{ax_res.stderr}"

    checked = 0
    for _m in re.finditer(r"'([^']+)' does not depend on any axioms", ax_res.stdout):
        checked += 1
    for m in re.finditer(r"'([^']+)' depends on axioms:\s*\[([^\]]*)\]", ax_res.stdout, flags=re.S):
        checked += 1
        thm_name = m.group(1)
        used = {tok.strip() for tok in m.group(2).split(",") if tok.strip()}
        disallowed = used - ALLOWED_AXIOMS
        assert not disallowed, f"Disallowed axioms {disallowed} in {thm_name}"
    requested = re.findall(r"^#print axioms (\S+)", (LEAN_DIR / "CheckAxioms.lean").read_text(encoding="utf-8"), re.M)
    reported = re.findall(r"'([^']+)' (?:does not depend on any|depends on) axioms", ax_res.stdout)
    assert len(set(requested)) == len(requested) == checked == 142
    assert sorted(reported) == sorted(requested)
    assert sum(name.startswith("Emergence.L1RicciFunnelGap.") for name in reported) == 8
    assert sum(name.startswith("Emergence.SynapticInertiaFlatBarrier.") for name in reported) == 7
    assert sum(name.startswith("Emergence.FlatSurfaceDistanceBound.") for name in reported) == 8
    assert sum(name.startswith("Emergence.FlatSheetLocalBarrier.") for name in reported) == 7
    assert sum(name.startswith("Emergence.LambdaScaleHremdPumping.") for name in reported) == 7

    assert sum(name.startswith("EmergenceProofs.GHremdCancellation.") for name in reported) == 6

    # A name alone would also match a theorem with weakened conclusions.
    contract = (LEAN_DIR / "CheckExchange.lean").read_text(encoding="utf-8")
    expected = re.findall(r"^  @(\w+)$", contract, re.M)
    assert sorted("Emergence.LambdaScaleHremdPumping." + name for name in expected) == sorted(
        name for name in reported if name.startswith("Emergence.LambdaScaleHremdPumping.")
    )
    subprocess.run([lake, "env", "lean", "CheckExchange.lean"], cwd=LEAN_DIR, env=env,
                   timeout=120, check=True)


def test_q4_types_from_archived_challenge():
    """Check all seven frozen signatures against the actual proof terms."""
    import hashlib
    import json
    challenge = (LEAN_DIR / "challenges/Q4PinchOffChallenge.lean.in").read_text(encoding="utf-8")
    definitions = (LEAN_DIR / "EmergenceProofs/Q4PinchOffDefs.lean").read_text(encoding="utf-8")
    assert hashlib.sha256(challenge.encode()).hexdigest() == "c7c9ad3395024567c70d2a8c8a0456d8f1bb071802865cce5f6b0483275493c5"
    assert hashlib.sha256(definitions.encode()).hexdigest() == "ae226a4a6fd9fe267f2ae375401d0d1716314e65ee5b9324da6126ef3042ba1f"
    cfg = json.loads((LEAN_DIR / "comparator_q4.json").read_text())
    prefix = "EmergenceProofs.Q4PinchOffNoGo"
    checks = ["import " + prefix, "open " + prefix]
    names = []
    for name, signature in re.findall(r"^theorem (\w+)(.*?) := sorry", challenge, re.M | re.S):
        binders, goal = signature.split(" :\n", 1)
        if binders.strip():
            goal = "∀ " + binders.strip() + ",\n" + goal
        checks.append("example : " + goal + " := @" + name)
        names.append(prefix + "." + name)
    assert len(names) == 7 and names == cfg["theorem_names"]
    audited = (LEAN_DIR / "CheckAxioms.lean").read_text(encoding="utf-8")
    assert all(("#print axioms " + n) in audited.splitlines() for n in names)
    lake = _find_lake()
    if lake is None:
        pytest.skip("Lean 4 is unavailable")
    env = os.environ.copy()
    env["PATH"] = str(Path(lake).parent) + os.pathsep + env.get("PATH", "")
    subprocess.run([lake, "build", prefix], cwd=LEAN_DIR, env=env, timeout=180, check=True)
    subprocess.run([lake, "env", "lean", "--stdin"], cwd=LEAN_DIR, env=env, timeout=120,
                   input="\n\n".join(checks).encode("utf-8"), check=True)


def test_connected_q4_types_from_archived_challenge():
    """Check all ten frozen Theorem 29 signatures against compiled proof terms."""
    import hashlib
    import json
    challenge = (LEAN_DIR / "challenges/ConnectedQ4HandleChallenge.lean.in").read_text(encoding="utf-8")
    definitions = (LEAN_DIR / "EmergenceProofs/ConnectedQ4HandleDefs.lean").read_text(encoding="utf-8")
    assert hashlib.sha256(challenge.encode()).hexdigest() == "6527036d03fbc200acad4cdc06476f8187626af57209869498ee494cba31ad5b"
    assert hashlib.sha256(definitions.encode()).hexdigest() == "46e2f25a8701c3f8bcb07772496b337ea9d19c72f69f671c747dbac73b60ce00"
    cfg = json.loads((LEAN_DIR / "comparator_connected_q4.json").read_text())
    prefix = "EmergenceProofs.ConnectedQ4Handle"
    checks = [
        "import EmergenceProofs.Q4PinchOffNoGo",
        "import " + prefix,
        "open EmergenceProofs.Q4PinchOffNoGo",
        "open " + prefix,
    ]
    names = []
    for name, signature in re.findall(r"^theorem (\w+)(.*?) := sorry", challenge, re.M | re.S):
        binders, goal = signature.split(" :\n", 1)
        if binders.strip():
            goal = "∀ " + binders.strip() + ",\n" + goal
        checks.append("example : " + goal + " := @" + name)
        names.append(prefix + "." + name)
    assert len(names) == 10 and names == cfg["theorem_names"]
    audited = (LEAN_DIR / "CheckAxioms.lean").read_text(encoding="utf-8")
    assert all(("#print axioms " + n) in audited.splitlines() for n in names)
    lake = _find_lake()
    if lake is None:
        pytest.skip("Lean 4 is unavailable")
    env = os.environ.copy()
    env["PATH"] = str(Path(lake).parent) + os.pathsep + env.get("PATH", "")
    subprocess.run([lake, "build", prefix], cwd=LEAN_DIR, env=env, timeout=180, check=True)
    subprocess.run([lake, "env", "lean", "--stdin"], cwd=LEAN_DIR, env=env, timeout=120,
                   input="\n\n".join(checks).encode("utf-8"), check=True)
