#!/usr/bin/env python3
"""Recompute and verify headline metrics and regenerate SVG figures."""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data" / "summary_metrics.json").read_text(encoding="utf-8"))


def main() -> int:
    st = DATA["qwen4_5run_stability"]
    total_tasks = (
        st["pass_5_of_5_steady"]
        + st["pass_4_of_5"]
        + st["pass_3_of_5"]
        + st["pass_2_of_5"]
        + st["pass_1_of_5"]
        + st["pass_0_of_5_zero"]
    )
    assert total_tasks == 89, f"Expected 89 tasks, got {total_tasks}"
    ev = (
        st["pass_5_of_5_steady"] * 1.0
        + st["pass_4_of_5"] * 0.8
        + st["pass_3_of_5"] * 0.6
        + st["pass_2_of_5"] * 0.4
        + st["pass_1_of_5"] * 0.2
    )
    assert abs(ev - 44.40) < 1e-6, f"Expected EV=44.40, got {ev}"

    fs_16 = DATA["failure_stage_decomposition"]["v16"]
    fs_20 = DATA["failure_stage_decomposition"]["v20_1"]
    assert round(fs_16["pre_verify_exhaustion_or_timeout"] / fs_16["total_fails"] * 100, 1) == 71.4
    assert round(fs_20["pre_verify_exhaustion_or_timeout"] / fs_20["total_fails"] * 100, 1) == 76.1

    rep = DATA["offline_89_replay"]
    bo2_s = rep["unconditional_bo2_v20_1"]["extra_seconds"]
    l1_16_save = (1.0 - rep["selective_v22_1"]["L1_audit_v16"]["est_extra_seconds"] / bo2_s) * 100
    l1_20_save = (1.0 - rep["selective_v22_1"]["L1_audit_v20_1"]["est_extra_seconds"] / bo2_s) * 100
    assert round(l1_16_save, 1) == 93.5
    assert round(l1_20_save, 1) == 96.6

    by_ver = {row["version"]: row for row in DATA["live_bo2mix12_glm_c4"]}
    open10_drop = (by_ver["v22"]["non_tail_10_open_s"] / by_ver["v21"]["non_tail_10_open_s"] - 1.0) * 100
    api_drop = (by_ver["v22"]["main_api_s"] / by_ver["v21"]["main_api_s"] - 1.0) * 100
    assert round(open10_drop, 1) == -36.4
    assert round(api_drop, 1) == -28.1

    subprocess.run([sys.executable, str(ROOT / "scripts" / "generate_figures.py")], check=True)
    for svg in ("fig1_small_sample_vs_full89.svg", "fig2_89task_gate_tradeoff.svg", "fig3_live_bo2mix12_ablation.svg"):
        p = ROOT / "figures" / svg
        assert p.exists() and p.stat().st_size > 4000, f"Missing or empty SVG: {p}"

    print("ALL METRICS AND FIGURES VERIFIED OK:")
    print(f"  5-run empirical EV       = {ev:.2f} / 89 (pass@5 union = {st['pass_at_5_union']}/89)")
    print(f"  Pre-verify failure share = 71.4% (v16) / 76.1% (v20.1)")
    print(f"  L1 review time savings   = {l1_16_save:.1f}% (v16) / {l1_20_save:.1f}% (v20.1)")
    print(f"  Live 10-task open delta  = {open10_drop:.1f}% | mainAPI delta = {api_drop:.1f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
