#!/usr/bin/env python3
"""Generate publication-grade SVG figures for the CS2680 Final Project blog post.

All plotted numbers are derived from the archived Terminal-Bench 2.0 full-89 runs
(`v9`, `v12`, `v14`, `v16`, `v20.1`), the 89-task dual-baseline production replay
(`v16` & `v20.1`), and the 5-generation `bo2mix12` controlled live runs (`v16`..`v22`).
"""

from __future__ import annotations

import html
import pathlib

OUT_DIR = pathlib.Path(__file__).resolve().parent.parent / 'figures'

FONT_STACK = (
    "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Hiragino Sans GB', "
    "'Noto Sans CJK SC', 'Inter', 'Segoe UI', sans-serif"
)
MONO_STACK = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

# Grayscale- & colorblind-distinguishable academic palette
NAVY = "#0f172a"
SLATE = "#334155"
MUTED = "#64748b"
BORDER = "#cbd5e1"
GRID = "#e2e8f0"
BG_CARD = "#f8fafc"
BLUE = "#2563eb"
BLUE_LIGHT = "#dbeafe"
CRIMSON = "#dc2626"
CRIMSON_LIGHT = "#fee2e2"
AMBER = "#d97706"
EMERALD = "#059669"
EMERALD_LIGHT = "#d1fae5"
PURPLE = "#7c3aed"
GRAY_BAR = "#94a3b8"


def _esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def _svg_header(width: int, height: int, title: str) -> list[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-label="{_esc(title)}">',
        f"  <title>{_esc(title)}</title>",
        "  <style>",
        f"    text {{ font-family: {FONT_STACK}; fill: {NAVY}; }}",
        f"    .mono {{ font-family: {MONO_STACK}; }}",
        f"    .title {{ font-size: 16px; font-weight: 700; fill: {NAVY}; }}",
        f"    .subtitle {{ font-size: 12px; font-weight: 400; fill: {MUTED}; }}",
        f"    .panel-title {{ font-size: 13.5px; font-weight: 700; fill: {NAVY}; }}",
        f"    .axis-label {{ font-size: 11.5px; font-weight: 600; fill: {SLATE}; }}",
        f"    .tick {{ font-size: 10.8px; fill: {MUTED}; }}",
        f"    .val {{ font-size: 11.5px; font-weight: 700; fill: {NAVY}; }}",
        f"    .note {{ font-size: 10.8px; fill: {SLATE}; }}",
        "  </style>",
        f'  <rect x="0" y="0" width="{width}" height="{height}" rx="10" fill="#ffffff" stroke="{BORDER}" stroke-width="1.2"/>',
    ]


def build_fig1() -> str:
    """Figure 1: Small-sample BO2 illusion vs. 89-task stability & failure cliff."""
    W, H = 960, 465
    out = _svg_header(W, H, "小样本双解幻觉 vs 全量 89 题稳定性与前置耗尽悬崖")

    out.append('  <text x="26" y="32" class="title">图 1：小样本双解幻觉（+33.3 pp）vs 全量 89 题反跌（−4.5 pp）与失分阶段解剖</text>')
    out.append(
        '  <text x="26" y="51" class="subtitle">'
        "模型：Qwen4-35B-A3B-W4A16（3B 激活参数，单张 A100-40GB 托管 SGLang 1.0.1，5 轮全量共 445 条容器轨迹）"
        "</text>"
    )

    # ---------------- Panel A (Left): 12-task subset vs 89-task full ----------------
    px, py, pw, ph = 24, 68, 412, 372
    out.append(f'  <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="8" fill="{BG_CARD}" stroke="{GRID}"/>')
    out.append(f'  <text x="{px + 16}" y="{py + 25}" class="panel-title">A. 同一套无条件 BO2 在小样本与全量集上的反转</text>')

    chart_x, chart_y, chart_w, chart_h = px + 54, py + 54, 332, 236
    for pct in (0, 20, 40, 60, 80, 100):
        yy = chart_y + chart_h - (pct / 100.0) * chart_h
        stroke = BORDER if pct == 0 else GRID
        out.append(f'  <line x1="{chart_x}" y1="{yy:.1f}" x2="{chart_x + chart_w}" y2="{yy:.1f}" stroke="{stroke}" stroke-width="1"/>')
        out.append(f'  <text x="{chart_x - 8}" y="{yy + 4:.1f}" text-anchor="end" class="tick">{pct}%</text>')

    out.append(
        f'  <text x="{px + 16}" y="{chart_y + chart_h / 2:.1f}" text-anchor="middle" '
        f'transform="rotate(-90 {px + 16} {chart_y + chart_h / 2:.1f})" class="axis-label">任务解决率 (%)</text>'
    )

    # Reference line on Full-89 side: pass@5 = 66.3%
    y_pass5 = chart_y + chart_h - 0.663 * chart_h
    out.append(
        f'  <line x1="{chart_x + 168}" y1="{y_pass5:.1f}" x2="{chart_x + chart_w}" y2="{y_pass5:.1f}" '
        f'stroke="{PURPLE}" stroke-width="1.5" stroke-dasharray="5,3"/>'
    )
    out.append(
        f'  <text x="{chart_x + chart_w - 2}" y="{y_pass5 - 7:.1f}" text-anchor="end" '
        f'font-size="10.2" font-weight="700" fill="{PURPLE}">5 轮并集 pass@5 = 66.3% (59/89)</text>'
    )

    groups = [
        ("12 题混合验证集", "(bo2mix12)", 50.0, "6/12", 83.3, "10/12", "+33.3 pp", EMERALD, chart_x + 24),
        ("TB2 全量基准", "(完整 89 题)", 52.8, "47/89", 48.3, "43/89", "−4.5 pp", CRIMSON, chart_x + 194),
    ]
    bw = 52
    for g_title, g_sub, v16_pct, v16_lbl, v20_pct, v20_lbl, delta_lbl, d_col, gx in groups:
        h1 = (v16_pct / 100.0) * chart_h
        y1 = chart_y + chart_h - h1
        out.append(f'  <rect x="{gx}" y="{y1:.1f}" width="{bw}" height="{h1:.1f}" rx="4" fill="{SLATE}"/>')
        out.append(f'  <text x="{gx + bw / 2:.1f}" y="{y1 - 17:.1f}" text-anchor="middle" class="val">{v16_pct:.1f}%</text>')
        out.append(f'  <text x="{gx + bw / 2:.1f}" y="{y1 - 4:.1f}" text-anchor="middle" class="tick">({v16_lbl})</text>')

        gx2 = gx + bw + 12
        h2 = (v20_pct / 100.0) * chart_h
        y2 = chart_y + chart_h - h2
        bar2_col = BLUE if v20_pct > v16_pct else CRIMSON
        out.append(f'  <rect x="{gx2}" y="{y2:.1f}" width="{bw}" height="{h2:.1f}" rx="4" fill="{bar2_col}"/>')
        out.append(f'  <text x="{gx2 + bw / 2:.1f}" y="{y2 - 17:.1f}" text-anchor="middle" class="val" fill="{bar2_col}">{v20_pct:.1f}%</text>')
        out.append(f'  <text x="{gx2 + bw / 2:.1f}" y="{y2 - 4:.1f}" text-anchor="middle" class="tick">({v20_lbl})</text>')

        # Clean delta pill centered inside the upper body of the BO2 bar (zero collision with lines/labels above)
        pill_cx = gx2 + bw / 2.0
        pill_y = y2 + 14.0
        out.append(
            f'  <rect x="{pill_cx - 24:.1f}" y="{pill_y:.1f}" width="48" height="17" rx="8.5" '
            f'fill="#ffffff" fill-opacity="0.95"/>'
        )
        out.append(
            f'  <text x="{pill_cx:.1f}" y="{pill_y + 12:.1f}" text-anchor="middle" '
            f'font-size="9.6" font-weight="700" fill="{d_col}">{delta_lbl}</text>'
        )

        mid_x = gx + bw + 6
        out.append(f'  <text x="{mid_x:.1f}" y="{chart_y + chart_h + 20:.1f}" text-anchor="middle" class="axis-label">{g_title}</text>')
        out.append(f'  <text x="{mid_x:.1f}" y="{chart_y + chart_h + 35:.1f}" text-anchor="middle" class="tick">{g_sub}</text>')

    ly = py + ph - 18
    out.append(f'  <rect x="{px + 26}" y="{ly - 9}" width="11" height="10" rx="2" fill="{SLATE}"/>')
    out.append(f'  <text x="{px + 42}" y="{ly}" class="note">v16（无双解单遍 verify）</text>')
    out.append(f'  <rect x="{px + 196}" y="{ly - 9}" width="11" height="10" rx="2" fill="{BLUE}"/>')
    out.append(f'  <rect x="{px + 210}" y="{ly - 9}" width="11" height="10" rx="2" fill="{CRIMSON}"/>')
    out.append(f'  <text x="{px + 226}" y="{ly}" class="note">v20.1（无条件 Best-of-2）</text>')

    # ---------------- Panel B (Right): 89-task 5-run stability + Failure stage cliff ----------------
    rx, ry, rw, rh = 452, 68, 484, 372
    out.append(f'  <rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="8" fill="{BG_CARD}" stroke="{GRID}"/>')
    out.append(f'  <text x="{rx + 16}" y="{ry + 25}" class="panel-title">B. 为什么事后双解救不了全量集？（稳定性与死因悬崖）</text>')

    out.append(f'  <text x="{rx + 16}" y="{ry + 52}" class="axis-label">1) 89 题五轮通过频次分布（单轮期望 EV = 22 + 22.4 = 44.4 题）</text>')
    bx, by, bw_tot, bh = rx + 16, ry + 64, rw - 32, 40
    buckets = [
        (22, "全稳 5/5", "22 题 (24.7%)", EMERALD),
        (23, "高把握 3–4/5", "23 题 (25.8%)", BLUE),
        (14, "拉锯 1–2/5", "14 题 (15.7%)", AMBER),
        (30, "五轮全败 0/5", "30 题 (33.7%)", SLATE),
    ]
    cur_x = bx
    for cnt, b_name, b_sub, col in buckets:
        seg_w = (cnt / 89.0) * bw_tot
        out.append(f'  <rect x="{cur_x:.1f}" y="{by}" width="{seg_w:.1f}" height="{bh}" fill="{col}" stroke="#ffffff" stroke-width="1.5"/>')
        cx = cur_x + seg_w / 2.0
        out.append(f'  <text x="{cx:.1f}" y="{by + 16}" text-anchor="middle" font-size="10.2" font-weight="700" fill="#ffffff">{b_name}</text>')
        out.append(f'  <text x="{cx:.1f}" y="{by + 31}" text-anchor="middle" font-size="9.5" fill="#f8fafc">{b_sub}</text>')
        cur_x += seg_w

    out.append(f'  <text x="{rx + 16}" y="{ry + 136}" class="axis-label">2) 全部失败轨迹死因切分：超七成失败从未到达交卷门禁</text>')

    fail_rows = [
        ("v16 失败 (42 题)", 30, 12, "30/42 (71.4%) 未过 verify 耗尽", "假阳性 28.6%", ry + 150),
        ("v20.1 失败 (46 题)", 35, 11, "35/46 (76.1%) 未过 verify 耗尽", "假阳性 23.9%", ry + 202),
    ]
    label_w = 108
    bar_max_w = bw_tot - label_w
    for r_lbl, pre_cnt, fp_cnt, pre_txt, fp_txt, row_y in fail_rows:
        tot = pre_cnt + fp_cnt
        w_pre = (pre_cnt / tot) * bar_max_w
        w_fp = (fp_cnt / tot) * bar_max_w
        sx = bx + label_w
        out.append(f'  <text x="{sx - 8}" y="{row_y + 21}" text-anchor="end" font-size="11" font-weight="600" fill="{SLATE}">{r_lbl}</text>')
        out.append(f'  <rect x="{sx:.1f}" y="{row_y}" width="{w_pre:.1f}" height="34" rx="3" fill="{CRIMSON}"/>')
        out.append(f'  <text x="{sx + w_pre / 2:.1f}" y="{row_y + 21}" text-anchor="middle" font-size="10.4" font-weight="700" fill="#ffffff">{pre_txt}</text>')
        out.append(f'  <rect x="{sx + w_pre + 2:.1f}" y="{row_y}" width="{w_fp - 2:.1f}" height="34" rx="3" fill="{AMBER}"/>')
        out.append(f'  <text x="{sx + w_pre + w_fp / 2:.1f}" y="{row_y + 21}" text-anchor="middle" font-size="9.6" font-weight="700" fill="#ffffff">{fp_txt}</text>')

    cy = ry + 258
    out.append(
        f'  <rect x="{bx}" y="{cy}" width="{bw_tot}" height="96" rx="6" '
        f'fill="{CRIMSON_LIGHT}" stroke="{CRIMSON}" stroke-width="1"/>'
    )
    out.append(
        f'  <text x="{bx + 12}" y="{cy + 22}" font-size="11.2" font-weight="700" fill="{CRIMSON}">'
        "核心错配机制（为什么双解在 89 题上做负功）："
        "</text>"
    )
    out.append(
        f'  <text x="{bx + 12}" y="{cy + 44}" class="note">'
        "• 前置悬崖：71.4%–76.1% 失败卡死在探索/编译耗时，事后 BO2 触发率 = 0%。"
        "</text>"
    )
    out.append(
        f'  <text x="{bx + 12}" y="{cy + 64}" class="note">'
        "• 稳题误扰：33 次双解中 18/22（81.8%）落在全稳题上，白烧 13.6% 总秒数。"
        "</text>"
    )
    out.append(
        f'  <text x="{bx + 12}" y="{cy + 84}" class="note">'
        "• 并发挤占：无收益重跑争抢单卡 KV 槽位与容器 CPU，反致长尾题净跌 −4 题。"
        "</text>"
    )

    out.append("</svg>")
    return "\n".join(out)


def build_fig2() -> str:
    """Figure 2: 89-task dual-baseline offline replay tradeoff (3 panels)."""
    W, H = 960, 420
    out = _svg_header(W, H, "89 题离线回放：稳题误扰率、目标召回率与复核算力开销对比")

    out.append('  <text x="24" y="32" class="title">图 2：89 题双基线（v16 &amp; v20.1）生产代码离线回放——从无差别双解到三层轻量护栏</text>')
    out.append(
        '  <text x="24" y="51" class="subtitle">'
        "基于全部 178 条真实容器轨迹精确回放（22 道 5/5 全稳金丝雀 + 37 道波动题 + 30 道全败题；100% 清除题面关键词耦合）"
        "</text>"
    )

    pw, ph = 294, 330
    py = 68
    p_xs = [22, 333, 644]

    # ---------- Panel A: Steady-task false disturbance (Lower is better) ----------
    ax = p_xs[0]
    out.append(f'  <rect x="{ax}" y="{py}" width="{pw}" height="{ph}" rx="8" fill="{BG_CARD}" stroke="{GRID}"/>')
    out.append(f'  <text x="{ax + 14}" y="{py + 24}" class="panel-title">A. 22 道全稳题误扰率（越低越好）</text>')
    out.append(f'  <text x="{ax + 14}" y="{py + 42}" class="tick">无故重跑稳题会浪费 KV 缓存与并发槽位</text>')

    a_items = [
        ("v20.1 无条件 BO2", 81.8, "18/22", CRIMSON),
        ("v21 文件启发式门控", 77.3, "17/22", AMBER),
        ("v22.1 L1 轻复核 (v16)", 13.6, "3/22", BLUE),
        ("v22.1 L1 轻复核 (v20.1)", 4.5, "1/22", BLUE),
        ("v22.1 L2 中期换路 (v16)", 0.0, "0/22", EMERALD),
        ("v22.1 L3 末期防绕过", 0.0, "0/22", EMERALD),
    ]
    bar_x = ax + 136
    bar_max = 82
    for idx, (lbl, pct, frac, col) in enumerate(a_items):
        yy = py + 66 + idx * 41
        out.append(f'  <text x="{bar_x - 7}" y="{yy + 15}" text-anchor="end" font-size="10.4" font-weight="600" fill="{SLATE}">{lbl}</text>')
        w = max(2.5, (pct / 100.0) * bar_max)
        out.append(f'  <rect x="{bar_x}" y="{yy}" width="{w:.1f}" height="22" rx="3" fill="{col}"/>')
        out.append(f'  <text x="{bar_x + w + 5:.1f}" y="{yy + 15}" font-size="10.2" font-weight="700" fill="{col}">{pct:.1f}% ({frac})</text>')

    # ---------- Panel B: Target Failure / Defect Recall (Higher is better) ----------
    bx = p_xs[1]
    out.append(f'  <rect x="{bx}" y="{py}" width="{pw}" height="{ph}" rx="8" fill="{BG_CARD}" stroke="{GRID}"/>')
    out.append(f'  <text x="{bx + 14}" y="{py + 24}" class="panel-title">B. 失分靶点覆盖与熔断纯度</text>')
    out.append(f'  <text x="{bx + 14}" y="{py + 42}" class="tick">各自瞄准交卷假阳性、中期卡死与硬墙止损</text>')

    b_items = [
        ("v21 门控命中波动假阳性", 0.0, "0/6", CRIMSON),
        ("L1 轻复核召回全量假阳性", 58.3, "7/12", BLUE),
        ("L2 换路命中 v16 波动败题", 50.0, "6/12", EMERALD),
        ("L2 换路命中 v20 波动败题", 62.5, "10/16", EMERALD),
        ("L3 拦截 verify=FAIL 交卷", 100.0, "3/3", PURPLE),
        ("tg≥4 负向硬墙熔断纯度", 100.0, "17/17", NAVY),
    ]
    bar_x2 = bx + 140
    bar_max2 = 76
    for idx, (lbl, pct, frac, col) in enumerate(b_items):
        yy = py + 66 + idx * 41
        out.append(f'  <text x="{bar_x2 - 7}" y="{yy + 15}" text-anchor="end" font-size="10.2" font-weight="600" fill="{SLATE}">{lbl}</text>')
        w = max(2.5, (pct / 100.0) * bar_max2)
        out.append(f'  <rect x="{bar_x2}" y="{yy}" width="{w:.1f}" height="22" rx="3" fill="{col}"/>')
        out.append(f'  <text x="{bar_x2 + w + 5:.1f}" y="{yy + 15}" font-size="10" font-weight="700" fill="{col}">{pct:.0f}% ({frac})</text>')

    # ---------- Panel C: Extra Verification / BO2 Compute Seconds (Lower is better) ----------
    cx = p_xs[2]
    out.append(f'  <rect x="{cx}" y="{py}" width="{pw}" height="{ph}" rx="8" fill="{BG_CARD}" stroke="{GRID}"/>')
    out.append(f'  <text x="{cx + 14}" y="{py + 24}" class="panel-title">C. 89 题额外复核耗时（秒）</text>')
    out.append(f'  <text x="{cx + 14}" y="{py + 42}" class="tick">相对无差别双解节省 93.5%–96.6% 时间</text>')

    c_items = [
        ("v20.1 无条件 BO2", 13176, "13,176 s (1,118 req)", CRIMSON),
        ("v21 文件启发式 BO2", 11562, "11,562 s (−12.2%)", AMBER),
        ("v22.1 L1 复核 (v16)", 855, "~855 s (−93.5%)", BLUE),
        ("v22.1 L1 复核 (v20.1)", 450, "~450 s (−96.6%)", EMERALD),
    ]
    max_s = 14000.0
    c_bar_x = cx + 16
    c_bar_max = pw - 32
    for idx, (lbl, sec, val_txt, col) in enumerate(c_items):
        yy = py + 68 + idx * 54
        out.append(f'  <text x="{c_bar_x}" y="{yy}" font-size="10.8" font-weight="600" fill="{SLATE}">{lbl}</text>')
        out.append(f'  <text x="{cx + pw - 16}" y="{yy}" text-anchor="end" font-size="10.6" font-weight="700" fill="{col}">{val_txt}</text>')
        w = max(5.0, (sec / max_s) * c_bar_max)
        out.append(f'  <rect x="{c_bar_x}" y="{yy + 7}" width="{c_bar_max}" height="18" rx="3" fill="#e2e8f0"/>')
        out.append(f'  <rect x="{c_bar_x}" y="{yy + 7}" width="{w:.1f}" height="18" rx="3" fill="{col}"/>')

    out.append(
        f'  <rect x="{cx + 14}" y="{py + 280}" width="{pw - 28}" height="38" rx="5" '
        f'fill="{EMERALD_LIGHT}" stroke="{EMERALD}" stroke-width="1"/>'
    )
    out.append(
        f'  <text x="{cx + pw / 2:.1f}" y="{py + 303}" text-anchor="middle" '
        f'font-size="10.4" font-weight="700" fill="{EMERALD}">API 请求从 1,118 次降至 ~30–57 次 (−95%+)</text>'
    )

    out.append("</svg>")
    return "\n".join(out)


def build_fig3() -> str:
    """Figure 3: Live 5-generation bo2mix12 apple-to-apple ablation on GLM-5.3-flash."""
    W, H = 960, 445
    out = _svg_header(W, H, "GLM-5.3-flash 12 题混合集五代架构实网苹果对苹果消融")

    out.append('  <text x="24" y="32" class="title">图 3：12 题混合集（bo2mix12, c=4）五代实网消融——提速 36.4%、金丝雀全守与同源盲区</text>')
    out.append(
        '  <text x="24" y="51" class="subtitle">'
        "实网环境：GLM-5.3-flash，固定并发 c=4（v19–v22 全程 0 次 HTTP 429/5xx），严格相同任务序列（6 道金丝雀 + 6 道历史败题）"
        "</text>"
    )

    py, ph = 68, 305

    # ---------- Panel A: Score decomposition ----------
    ax, aw = 22, 294
    out.append(f'  <rect x="{ax}" y="{py}" width="{aw}" height="{ph}" rx="8" fill="{BG_CARD}" stroke="{GRID}"/>')
    out.append(f'  <text x="{ax + 14}" y="{py + 24}" class="panel-title">A. 12 题实网得分（金丝雀 + 靶题）</text>')

    cx0, cy0, cw0, ch0 = ax + 38, py + 52, 238, 195
    for sc in (0, 3, 6, 9, 12):
        yy = cy0 + ch0 - (sc / 12.0) * ch0
        out.append(f'  <line x1="{cx0}" y1="{yy:.1f}" x2="{cx0 + cw0}" y2="{yy:.1f}" stroke="{GRID}"/>')
        out.append(f'  <text x="{cx0 - 6}" y="{yy + 4:.1f}" text-anchor="end" class="tick">{sc}</text>')

    versions = [
        ("v16", 6, 0, "6/12"),
        ("v19", 6, 2, "8/12"),
        ("v20", 6, 3, "9/12"),
        ("v21", 5, 4, "9/12*"),
        ("v22", 6, 2, "8/12"),
    ]
    bw = 30
    gap = 17
    for i, (v_name, can_sc, tgt_sc, tot_lbl) in enumerate(versions):
        gx = cx0 + 10 + i * (bw + gap)
        h_can = (can_sc / 12.0) * ch0
        h_tgt = (tgt_sc / 12.0) * ch0
        y_can = cy0 + ch0 - h_can
        y_tgt = y_can - h_tgt
        can_col = CRIMSON if can_sc < 6 else SLATE
        tgt_col = EMERALD if v_name == "v22" else BLUE
        out.append(f'  <rect x="{gx}" y="{y_can:.1f}" width="{bw}" height="{h_can:.1f}" fill="{can_col}"/>')
        if tgt_sc > 0:
            out.append(f'  <rect x="{gx}" y="{y_tgt:.1f}" width="{bw}" height="{h_tgt:.1f}" fill="{tgt_col}"/>')
        out.append(f'  <text x="{gx + bw / 2:.1f}" y="{y_tgt - 6:.1f}" text-anchor="middle" font-size="10.8" font-weight="700">{tot_lbl}</text>')
        out.append(f'  <text x="{gx + bw / 2:.1f}" y="{cy0 + ch0 + 16:.1f}" text-anchor="middle" class="axis-label">{v_name}</text>')

    out.append(f'  <rect x="{ax + 14}" y="{py + 275}" width="10" height="10" rx="2" fill="{SLATE}"/>')
    out.append(f'  <text x="{ax + 28}" y="{py + 284}" font-size="10" fill="{SLATE}">金丝雀(6) *v21 丢 #11</text>')
    out.append(f'  <rect x="{ax + 156}" y="{py + 275}" width="10" height="10" rx="2" fill="{EMERALD}"/>')
    out.append(f'  <text x="{ax + 170}" y="{py + 284}" font-size="10" fill="{SLATE}">翻盘靶题 (#0, #3)</text>')

    # ---------- Panel B: Non-tail 10-task open time & mainAPI time ----------
    bx, bw_p = 333, 294
    out.append(f'  <rect x="{bx}" y="{py}" width="{bw_p}" height="{ph}" rx="8" fill="{BG_CARD}" stroke="{GRID}"/>')
    out.append(f'  <text x="{bx + 14}" y="{py + 24}" class="panel-title">B. 常规 10 题总开启与 mainAPI 秒数</text>')
    out.append(f'  <text x="{bx + 14}" y="{py + 41}" class="tick">剔除 #0/#6 两道长尾题后衡量真实日常开销</text>')

    cx1, cy1, cw1, ch1 = bx + 46, py + 60, 230, 187
    for sec in (0, 2000, 4000, 6000, 8000):
        yy = cy1 + ch1 - (sec / 8500.0) * ch1
        out.append(f'  <line x1="{cx1}" y1="{yy:.1f}" x2="{cx1 + cw1}" y2="{yy:.1f}" stroke="{GRID}"/>')
        out.append(f'  <text x="{cx1 - 6}" y="{yy + 4:.1f}" text-anchor="end" class="tick">{sec // 1000}k</text>')

    cost_rows = [
        ("v20 (双解)", 6624, 2148, BLUE),
        ("v21 (伪门控)", 7795, 3848, AMBER),
        ("v22 (零双解)", 4959, 2768, EMERALD),
    ]
    for i, (lbl, open10, main_api, col) in enumerate(cost_rows):
        gx = cx1 + 14 + i * 74
        h_open = (open10 / 8500.0) * ch1
        y_open = cy1 + ch1 - h_open
        out.append(f'  <rect x="{gx}" y="{y_open:.1f}" width="26" height="{h_open:.1f}" rx="3" fill="{col}"/>')
        out.append(f'  <text x="{gx + 13}" y="{y_open - 5:.1f}" text-anchor="middle" font-size="9.8" font-weight="700" fill="{col}">{open10}</text>')

        gx2 = gx + 29
        h_api = (main_api / 8500.0) * ch1
        y_api = cy1 + ch1 - h_api
        out.append(f'  <rect x="{gx2}" y="{y_api:.1f}" width="24" height="{h_api:.1f}" rx="3" fill="{GRAY_BAR}"/>')
        out.append(f'  <text x="{gx2 + 12}" y="{y_api - 5:.1f}" text-anchor="middle" font-size="9.5" font-weight="600" fill="{SLATE}">{main_api}</text>')

        out.append(f'  <text x="{gx + 26}" y="{cy1 + ch1 + 16:.1f}" text-anchor="middle" font-size="10.5" font-weight="600">{lbl}</text>')

    out.append(f'  <rect x="{bx + 16}" y="{py + 275}" width="10" height="10" rx="2" fill="{EMERALD}"/>')
    out.append(f'  <text x="{bx + 30}" y="{py + 284}" font-size="10" fill="{SLATE}">10 题开启 (−36.4%)</text>')
    out.append(f'  <rect x="{bx + 150}" y="{py + 275}" width="10" height="10" rx="2" fill="{GRAY_BAR}"/>')
    out.append(f'  <text x="{bx + 164}" y="{py + 284}" font-size="10" fill="{SLATE}">12 题 mainAPI (−28.1%)</text>')

    # ---------- Panel C: Per-canary speedup v21 -> v22 ----------
    cx_p, cw_p = 644, 294
    out.append(f'  <rect x="{cx_p}" y="{py}" width="{cw_p}" height="{ph}" rx="8" fill="{BG_CARD}" stroke="{GRID}"/>')
    out.append(f'  <text x="{cx_p + 14}" y="{py + 24}" class="panel-title">C. 金丝雀稳题去双解前后单题秒数</text>')
    out.append(f'  <text x="{cx_p + 14}" y="{py + 41}" class="tick">省去无收益 Attempt 2 后稳题耗时断崖回落</text>')

    canaries = [
        ("break-filter-js", 898, 421, "−53%"),
        ("extract-elf", 886, 165, "−81%"),
        ("sanitize-git-repo", 733, 117, "−84%"),
        ("nginx-req-log", 296, 81, "−73%"),
    ]
    max_c = 980.0
    cb_x = cx_p + 106
    cb_max = 102
    for i, (t_name, s21, s22, pct_saved) in enumerate(canaries):
        yy = py + 64 + i * 52
        out.append(f'  <text x="{cb_x - 8}" y="{yy + 18}" text-anchor="end" font-size="10.2" font-weight="600" fill="{SLATE}">{t_name}</text>')
        w21 = (s21 / max_c) * cb_max
        w22 = (s22 / max_c) * cb_max
        out.append(f'  <rect x="{cb_x}" y="{yy}" width="{w21:.1f}" height="13" rx="2" fill="{AMBER}"/>')
        out.append(f'  <text x="{cb_x + w21 + 4:.1f}" y="{yy + 10.5}" font-size="9.6" fill="{AMBER}" font-weight="600">v21: {s21}s</text>')
        out.append(f'  <rect x="{cb_x}" y="{yy + 16}" width="{w22:.1f}" height="13" rx="2" fill="{EMERALD}"/>')
        out.append(f'  <text x="{cb_x + w22 + 4:.1f}" y="{yy + 26.5}" font-size="9.8" fill="{EMERALD}" font-weight="700">v22: {s22}s ({pct_saved})</text>')

    by_bot = 386
    out.append(
        f'  <rect x="22" y="{by_bot}" width="916" height="44" rx="6" '
        f'fill="{BLUE_LIGHT}" stroke="{BLUE}" stroke-width="1"/>'
    )
    out.append(
        f'  <text x="36" y="{by_bot + 18}" font-size="11" font-weight="700" fill="{NAVY}">'
        "实网正负结论闭环："
        "Layer 1 轻复核 5 题总耗仅 228 s（较 v21 BO2 2,217 s 省 89.7%），但同模型单解检出率为 0/5（同源假设盲区）；"
        "</text>"
    )
    out.append(
        f'  <text x="36" y="{by_bot + 35}" font-size="10.8" fill="{SLATE}">'
        "同时当场捕获 verify_collect 长 heredoc 撞内联写拦截被锁存为 blackbox_fail_gate 的死锁 Bug（拖慢 #0 约 1,500 s），已在最终提交 v22.1 根治。"
        "</text>"
    )

    out.append("</svg>")
    return "\n".join(out)


def main() -> None:
    figs = {
        "fig1_small_sample_vs_full89.svg": build_fig1(),
        "fig2_89task_gate_tradeoff.svg": build_fig2(),
        "fig3_live_bo2mix12_ablation.svg": build_fig3(),
    }
    for name, content in figs.items():
        path = OUT_DIR / name
        path.write_text(content, encoding="utf-8")
        print(f"Wrote {path} ({len(content)} bytes)")


if __name__ == "__main__":
    main()
