"""Offline diagnostic for two pinned phase rules. No Forge, launcher or live saves.
Python 3.10+, javac/java, rustc. See docs/horizon/checks.md. Exit 1 = parity differences.
"""

import argparse
import collections
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

JREF = "b9ee408c9047fab1b49e437254077f8a459e304b"
RREF = "4c60cbcff49f8c546b631810c32fd08e89c21a4c"
JPATH = "legacy/coordinator/src/main/java/dev/deadearth/legacy/NativeSrp.java"
RPATH = "horizon-native-mods/srp_core/src/lib.rs"


def checked(path, expected):
    s = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(s).hexdigest() != expected:
        raise ValueError(f"Unexpected revision of {path}")
    return s.decode("utf-8")


def block(s, name, indent=""):
    start = s.index("\n" + indent + name) + 1
    end = s.index("\n" + indent + "}", start) + len(indent) + 2
    return s[start:end]


def compare(cases, left, right):
    def index(rows):
        out = {}
        for row in rows:
            key, total, phase = map(int, row.split())
            if key in out or not 0 <= key < len(cases):
                raise ValueError("Duplicate or foreign observation")
            if not 0 <= phase <= 10:
                raise ValueError("Invalid phase")
            out[key] = (total, phase)
        if not cases or len(out) != len(cases):
            raise ValueError("Missing observation")
        return out

    a, b = index(left), index(right)
    result = []
    for key, (threshold, direction, phase, points, delta) in enumerate(cases):
        if a[key][0] != points + delta or b[key][0] != points + delta:
            raise ValueError(f"Inputs diverged before phase decision on {key}")
        diff = a[key][1] != b[key][1]
        result.append(
            dict(
                id=key,
                threshold=threshold,
                direction=direction,
                phase_before=phase,
                points_before=points,
                delta=delta,
                points_after=a[key][0],
                java_phase=a[key][1],
                rust_phase=b[key][1],
                fingerprint=(
                    f"phase/{direction}/{points + delta - threshold}/{b[key][1] - a[key][1]}"
                    if diff
                    else None
                ),
            )
        )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    root = Path(__file__).resolve().parents[2]
    parser.add_argument("--java", type=Path, default=root / JPATH)
    parser.add_argument(
        "--rust", type=Path, required=True, help=f"Path to {RPATH} at {RREF}"
    )
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    js = checked(
        args.java, "d1a000c4582ccd0afce931a9684798dd2d98884a40333932691bef07c8a10b43"
    )
    rs = checked(
        args.rust, "61a570ffea3062af25702342d803e1cce597fac0be06172c07a5c31a24709323"
    )
    const = re.search(r"(?ms)^const PHASE_THRESHOLDS: .*?^\];", rs).group()
    limits = list(map(int, re.findall(r"[0-9_]+", const.split(" = ")[1])))
    if len(limits) != 10 or sorted(set(limits)) != limits:
        raise ValueError("Expected ten unique ordered thresholds")
    cases = [
        (t, d, phase, initial, t + offset - initial)
        for i, t in enumerate(limits)
        for d, phase, initial in [("up", i, t - 2), ("down", i + 1, t + 2)]
        for offset in (-1, 0, 1)
    ]
    values = "".join(f"{k} {p} {x} {dx}\n" for k, (_, _, p, x, dx) in enumerate(cases))
    java = (
        """import java.util.Scanner;
class Phase {
  final int[] thresholds = {0, """
        + ",".join(map(str, limits))
        + """};
"""
        + block(js, "public int phaseFor(", "  ")
        + """
  public static void main(String[] args) {
    Phase ref = new Phase();
    Scanner sc = new Scanner(System.in);
    while (sc.hasNextInt()) {
      int id=sc.nextInt(); sc.nextInt();
      int points=sc.nextInt()+sc.nextInt();
      System.out.println(id+" "+points+" "+ref.phaseFor(points));
    }
  }
}
"""
    )
    parts = [
        "struct EvolutionState {",
        "impl Default for EvolutionState {",
        "fn phase_delay_seconds(",
        "fn needed_points(",
        "fn evolution_check_kills(",
        "fn evolution_reject(",
        "fn evolution_apply(",
    ]
    cap = re.search(r"(?m)^const EVOLUTION_POINT_CAP: .+;", rs).group()
    rust = (
        "#![allow(dead_code)]\n"
        + const
        + "\n"
        + cap
        + "\n"
        + "\n".join(block(rs, n) for n in parts)
        + """
fn main() {
    for line in std::io::stdin().lines() {
        let v: Vec<i32> = line.unwrap().split_whitespace().map(|x|x.parse().unwrap()).collect();
        let mut st = EvolutionState {phase:v[1], points:v[2], ..Default::default()};
        assert!(evolution_apply(&mut st, v[3], true, false, None, 1, 1000000));
        println!("{} {} {}",v[0],st.points,st.phase);
    }
}
"""
    )
    with tempfile.TemporaryDirectory(prefix="phase-probe-") as d:
        path = Path(d)
        (path / "Phase.java").write_text(java, encoding="utf-8")
        (path / "phase.rs").write_text(rust, encoding="utf-8")
        binary = path / ("probe.exe" if os.name == "nt" else "probe")
        subprocess.run(
            ["javac", "-encoding", "UTF-8", "Phase.java"], cwd=d, check=True, timeout=60
        )
        subprocess.run(
            ["rustc", "--edition=2021", "phase.rs", "-o", str(binary)],
            cwd=d,
            check=True,
            timeout=60,
        )

        def run(cmd):
            return subprocess.check_output(
                cmd, cwd=d, input=values, text=True, timeout=30
            ).splitlines()

        a = run(["java", "-cp", ".", "Phase"])
        b = run([str(binary)])
        if run(["java", "-cp", ".", "Phase"]) != a or run([str(binary)]) != b:
            raise ValueError("Nonrepeatable result")
    rows = compare(cases, a, b)
    if any(x["fingerprint"] for x in compare(cases, a, a)):
        raise ValueError("False alarm on identical results")
    for bad in [b[:-1], b + [b[-1]], ["0 0 0"] + b[1:]]:
        try:
            compare(cases, a, bad)
        except ValueError:
            continue
        raise ValueError("Incomplete, duplicate or unpaired data accepted")
    altered = a.copy()
    altered[0] = "0 " + a[0].split()[1] + " 1"
    if [r["id"] for r in compare(cases, a, altered) if r["fingerprint"]] != [0]:
        raise ValueError("Injected wrong phase missed")
    groups = collections.Counter(x["fingerprint"] for x in rows if x["fingerprint"])
    report = dict(
        kind="offline synthetic rule comparison",
        java=JREF,
        rust=RREF,
        thresholds_from="Rust PHASE_THRESHOLDS supplied to both",
        coverage=len(rows),
        differences=sum(groups.values()),
        groups=dict(groups),
        repeatable=True,
        comparator_controls="pass",
        observations=rows,
    )
    if args.out:
        with args.out.open("x", encoding="utf8") as f:
            json.dump(report, f, indent=2)
    print(json.dumps({k: v for k, v in report.items() if k != "observations"}))
    return int(bool(groups))


if __name__ == "__main__":
    try:
        result = main()
    except Exception as error:
        print("INVALID: " + str(error), file=sys.stderr)
        raise SystemExit(2) from error
    raise SystemExit(result)
