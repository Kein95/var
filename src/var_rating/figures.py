"""Regenerate the four paper figures from output/var-scored.json.

python -m var_rating.figures -> figures/fig{1..4}-*.pdf (needs the `figures` extra: matplotlib)
Two variants per figure: "" (Vietnamese labels) and "-en" (English, organiser name and URL withheld).
- fig1: one record (fmo) read as the organiser's page and as the VAR record.
- fig2: pipeline; anchors drawn as a held-out branch feeding validation, never the scorer (D2).
- fig3: risk vs popularity, one marker shape per organiser type so the figure survives greyscale.
- fig4: tier shares, whole dataset vs Vietnamese participation; counts asserted against the tier rows of paper Tables II and V.
Font: Times New Roman if installed, else matplotlib's fallback (layout unchanged, glyphs differ).
"""
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as mpatches  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch  # noqa: E402

from var_rating.paths import FIGURES as OUT  # noqa: E402
from var_rating.paths import OUTPUT  # noqa: E402

plt.rcParams["font.family"] = "Times New Roman"
plt.rcParams["mathtext.fontset"] = "stix"
plt.rcParams["pdf.fonttype"] = 42

OUT.mkdir(exist_ok=True)

with open(OUTPUT / "var-scored.json", encoding="utf-8") as f:
    records = json.load(f)
assert len(records) == 193, len(records)

T = {
    "vi": {
        "suffix": "",
        "org_page": "Trang của đơn vị tổ chức",
        "var_record": "Bản ghi VAR (fmo)",
        "medal_head": "Bảng huy chương",
        "medals": ["Vàng 10%", "Bạc 20%", "Đồng 30%"],
        "medal_sum": "60% thí sinh có huy chương",
        "no_medal": "40% không",
        "register": "Đăng ký (có lệ phí)",
        "source": "nguồn",
        "flag_source": "nguồn cờ",
        "derived": "suy ra",
        "coding": "mã hoá\n(manual v1.2)",
        "flags": "Cờ",
        "anchors": "Điểm neo (ngoài đơn vị tổ chức)",
        "anchor_lbl": ["A1 liên đoàn", "A2 bộ ngành", "A3 báo chí"],
        "risk_lbl": "rủi ro 71", "pop_lbl": "phổ biến 5",
        "risk_bands": ["C-High", "C-Mid", "C-Low"], "pop_bands": ["P-Low", "P-Mid", "P-High"],
        "tier": "bậc",
        "pipe": ["Danh sách\nhạt giống", "Thu thập\nbằng tác tử\n($\\leq$6 trang)",
                 "Kiểm định\n& gộp\n(194 $\\to$ 193)", "Bộ chấm\nđóng băng\n(v1.2)", "Lưới bậc"],
        "pipe_anchor": "Điểm neo A1–A3\ntừ nguồn ngoài",
        "pipe_valid": "Xác thực\n(AUC, §4.1)",
        "pipe_note": "không đi vào điểm số (D2)",
        "x_risk": "Điểm rủi ro (thấp = an toàn hơn)",
        "y_pop": "Chỉ số độ phổ biến",
        "all": "Toàn bộ tập dữ liệu (n=193)",
        "vn": "Có tham gia Việt Nam (n=53)",
        "share": "Tỷ lệ (%)",
    },
    "en": {
        "suffix": "-en",
        "org_page": "Organiser's page",
        "var_record": "VAR record",
        # the organiser of the worked example stays withheld: the figure shows the method, not a verdict on one body
        "site_url": "sites.google.com/view/[withheld]",
        "site_name": "[Organiser withheld] Olympiad",
        "medal_head": "Medal table",
        "medals": ["Gold 10%", "Silver 20%", "Bronze 30%"],
        "medal_sum": "60% of entrants receive a medal",
        "no_medal": "40% none",
        "register": "Register (entry fee)",
        "source": "source",
        "flag_source": "flag source",
        "derived": "derived",
        "coding": "coding\n(manual v1.2)",
        "flags": "Flags",
        "anchors": "Anchors (outside the organiser)",
        "anchor_lbl": ["A1 federation", "A2 ministry", "A3 press"],
        "risk_lbl": "risk 71", "pop_lbl": "popularity 5",
        "risk_bands": ["C-High", "C-Mid", "C-Low"], "pop_bands": ["P-Low", "P-Mid", "P-High"],
        "tier": "tier",
        "tier_axis": "Tier",  # EN only: x-axis label on fig4
        "conf_chip": False,   # EN only: confidence chip is not defined in the paper
        "fig1_compact": True,  # EN only: fig1 is drawn at its print width, see fig1()
        "fig3_compact": True,  # EN only: same for the scatter, see fig3()
        "fee_gloss": "fee non-refundable unless the exam is missed due to",  # EN gloss of the Vietnamese quote
        "intl_gloss": "authorised for many olympiads",  # EN only: paraphrase, keeps the page unsearchable
        "pipe": ["Seed list", "Agent\ncollection\n($\\leq$6 pages)",
                 "Validate\n& merge\n(194 $\\to$ 193)", "Frozen\nscorer\n(v1.2)", "Tier grid"],
        "pipe_anchor": "Anchors A1 to A3\nfrom outside sources",
        "pipe_valid": "Validation\n(AUC, §4.1)",
        "pipe_note": "never an input to the score (D2)",
        "x_risk": "Risk score (lower = safer)",
        "y_pop": "Popularity index",
        "all": "Whole dataset (n=193)",
        "vn": "Vietnamese participation (n=53)",
        "share": "Share (%)",
    },
}

NAVY, LIGHT, ORANGE = "#1b4965", "#e8f1f8", "#e58606"
type_style = {  # ColorBrewer-like, plus a marker per type so the figure survives greyscale
    "federation": ("#1b4965", "o"),
    "government": ("#5fa8d3", "s"),
    "nonprofit":  ("#2a9d8f", "^"),
    "university": ("#8e7dbe", "D"),
    "private":    ("#e58606", "v"),
    "opaque":     ("#b23a48", "X"),
}


def fig1(t):
    rec = next(r for r in records if r["id"] == "fmo")
    fee_url, fee_quote = rec["flags_evidence"]["no-refund-terms"]["url"], rec["flags_evidence"]["no-refund-terms"]["quote"]
    intl_url, intl_quote = rec["flags_evidence"]["intl-claim-unverifiable"]["url"], rec["flags_evidence"]["intl-claim-unverifiable"]["quote"]

    assert rec["award_rate_pct"] == 60 and rec["risk"] == 71 and rec["popularity"] == 5 and rec["tier"] == "D"
    assert fee_url.startswith("https://giaoduc.net.vn/") and intl_url.startswith("https://sites.google.com/view/fmovietnam")
    INK, RED = "#0b2942", "#b23a48"

    # Compact mode draws the figure at the width it is printed at (0.70 of a two-column text
    # block) instead of the full text width, so every label keeps the point size set below
    # rather than being scaled down by LaTeX. The narrower panels hold the same text: chips are
    # widened, each flag quote moves to its own line under its chip, and the page quote wraps to
    # three lines. Nothing is dropped.
    compact = t.get("fig1_compact", False)
    W_in = 5.01 if compact else 7.16
    fig, (axL, axR) = plt.subplots(1, 2, figsize=(W_in, 3.1 * W_in / 7.16),
                                   gridspec_kw={"wspace": 0.24 if compact else 0.16,
                                                "width_ratios": [1, 1.15]})
    for ax in (axL, axR):
        ax.axis("off"); ax.set_xlim(0, 1); ax.set_ylim(0, 1)

    def rbox(ax, x, y, w, h, fc, ec, lw=0.8, r=0.02):
        ax.add_patch(mpatches.FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                             linewidth=lw, edgecolor=ec, facecolor=fc))

    def chip(ax, x, y, text, w, fc=LIGHT, ec=NAVY, color=INK, fs=6.2, bold=False):
        rbox(ax, x, y, w, 0.07, fc, ec, r=0.035)
        ax.text(x + w / 2, y + 0.035, text, ha="center", va="center", fontsize=fs, color=color,
                weight="bold" if bold else "normal")

    # ---------- left: the organiser's page as a browser window ----------
    rbox(axL, 0.02, 0.02, 0.96, 0.96, "#ffffff", "#888888", lw=1.0)
    rbox(axL, 0.02, 0.88, 0.96, 0.10, "#e9e9e9", "#888888", lw=1.0)
    axL.scatter([0.07, 0.11, 0.15], [0.93] * 3, s=14, color=["#d9534f", "#f0ad4e", "#5cb85c"], linewidths=0)
    rbox(axL, 0.21, 0.905, 0.73, 0.05, "#ffffff", "#bbbbbb", lw=0.5, r=0.025)
    axL.text(0.24, 0.93, t.get("site_url", "sites.google.com/view/fmovietnam"), va="center", fontsize=6.2, color="#555555")
    axL.text(0.5, 0.80, t.get("site_name", "Fermat Mathematical Olympiad"), ha="center", va="center", fontsize=9.5, weight="bold", color="#1a1a1a")
    if compact:
        qy0, qh, qlines = 0.57, 0.19, (
            (0.725, "“…an authorized Vietnamese"),
            (0.665, "organization responsible for many"),
            (0.605, "international Olympiad competitions”"))
    else:
        qy0, qh, qlines = 0.60, 0.14, (
            (0.70, "“…an authorized Vietnamese organization responsible"),
            (0.64, "for many international Olympiad competitions”"))
    rbox(axL, 0.06, qy0, 0.88, qh, "#fff8e1", "#e0c36a", lw=0.6)
    for qy, qline in qlines:
        axL.text(0.5, qy, qline, ha="center", va="center", fontsize=6.4, style="italic", color="#3a3a3a")
    axL.text(0.5, 0.52, t["medal_head"], ha="center", va="center", fontsize=7.2, weight="bold", color="#1a1a1a")
    for x, c, lbl in zip((0.22, 0.5, 0.78), ("#d4af37", "#a8a9ad", "#b87333"), t["medals"], strict=False):
        axL.scatter([x], [0.43], s=170, color=c, edgecolors="#555555", linewidths=0.5, zorder=3)
        axL.text(x, 0.35, lbl, ha="center", va="center", fontsize=6.2, color="#333333")
    # share of entrants receiving any medal (award_rate_pct = 60, award_note G10/S20/B30)
    bx, bw_ = 0.10, 0.80
    for frac, c in ((0.10, "#d4af37"), (0.20, "#a8a9ad"), (0.30, "#b87333"), (0.40, "#eeeeee")):
        axL.add_patch(mpatches.Rectangle((bx, 0.245), bw_ * frac, 0.045, color=c, linewidth=0)); bx += bw_ * frac
    axL.add_patch(mpatches.Rectangle((0.10, 0.245), bw_, 0.045, fill=False, edgecolor="#777777", linewidth=0.5))
    axL.text(0.10, 0.215, t["medal_sum"], ha="left", va="top", fontsize=6.4, color="#333333")
    axL.text(0.90, 0.215, t["no_medal"], ha="right", va="top", fontsize=6.4, color="#777777")
    reg_w = 0.50 if compact else 0.44
    rbox(axL, 0.5 - reg_w / 2, 0.075, reg_w, 0.08, "#2b6cb0", "#2b6cb0", r=0.03)
    axL.text(0.5, 0.115, t["register"], ha="center", va="center", fontsize=6.8, weight="bold", color="#ffffff")

    # ---------- between: the coding step ----------
    # arrow centred in the real gap between the two panels (positions known once subplots_adjust has run)
    plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    gx0, gx1 = axL.get_position().x1, axR.get_position().x0
    gm = (gx0 + gx1) / 2
    fig.patches.append(FancyArrowPatch((gx0 + 0.006, 0.50), (gx1 - 0.004, 0.50), transform=fig.transFigure,
                                       arrowstyle="-|>", mutation_scale=13, linewidth=1.6, color=NAVY))
    fig.patches.append(mpatches.FancyBboxPatch((gm - 0.022, 0.535), 0.044, 0.06, transform=fig.transFigure,
                                               boxstyle="round,pad=0,rounding_size=0.012", linewidth=0,
                                               facecolor=NAVY))
    fig.text(gm, 0.565, "VAR", ha="center", va="center", fontsize=7.5, weight="bold", color="#ffffff")
    fig.text(gm, 0.46, t["coding"], ha="center", va="top", fontsize=6.4, color=INK, linespacing=1.15)

    # ---------- right: the VAR record as a scorecard ----------
    if compact:  # chip widths, x of the chips that share a row, and the y of every row
        cw = dict(org=0.44, entry=0.41, jury=0.35, arch=0.36, f5=0.36, f3=0.54)
        cx = dict(entry=0.53, arch=0.44, gloss5=0.07, gloss3=0.07)
        cy = dict(head=0.945, r1=0.838, r2=0.755, flags=0.712, f5=0.608, g5=0.573,
                  f3=0.478, g3=0.443, anch=0.396, circ=0.322, lbl=0.248, tier=0.228,
                  risk=0.128, pop=0.042)
    else:
        cw = dict(org=0.40, entry=0.38, jury=0.32, arch=0.34, f5=0.33, f3=0.42)
        cx = dict(entry=0.49, arch=0.41, gloss5=0.41, gloss3=0.50)
        cy = dict(head=0.93, r1=0.805, r2=0.715, flags=0.64, f5=0.535, g5=0.570,
                  f3=0.445, g3=0.480, anch=0.375, circ=0.300, lbl=0.235, tier=0.215,
                  risk=0.115, pop=0.035)

    rbox(axR, 0.02, 0.02, 0.96, 0.96, LIGHT, NAVY, lw=1.0)
    axR.text(0.06, cy["head"], t["var_record"], va="center", fontsize=8.5, weight="bold", color=INK)
    chip(axR, 0.06, cy["r1"], "organiser_type = private", cw["org"], fc="#ffffff")
    chip(axR, cx["entry"], cy["r1"], "entry_mode = open-fee", cw["entry"], fc="#ffffff")
    chip(axR, 0.06, cy["r2"], "jury_published = N", cw["jury"], fc="#ffffff")
    chip(axR, cx["arch"], cy["r2"], "results_archive = N", cw["arch"], fc="#ffffff")
    if t.get("conf_chip", True):
        chip(axR, 0.78, cy["r2"], "conf. L", 0.16, fc="#ffffff", ec="#888888", color="#555555")

    axR.text(0.06, cy["flags"], t["flags"], va="center", fontsize=6.8, weight="bold", color=INK)
    chip(axR, 0.06, cy["f5"], "F5 no-refund-terms", cw["f5"], fc="#fbe9ec", ec=RED, color=RED, bold=True)
    axR.text(cx["gloss5"], cy["g5"], "“" + t.get("fee_gloss", fee_quote[:44]) + "…”", va="center", fontsize=6.2, style="italic", color=INK)
    chip(axR, 0.06, cy["f3"], "F3 intl-claim-unverifiable", cw["f3"], fc="#fbe9ec", ec=RED, color=RED, bold=True)
    axR.text(cx["gloss3"], cy["g3"], "(" + t["derived"] + ") “" + t.get("intl_gloss", intl_quote[:30]) + "…”", va="center", fontsize=6.2,
             style="italic", color=INK)

    axR.text(0.06, cy["anch"], t["anchors"], va="center", fontsize=6.8, weight="bold", color=INK)
    for x, lbl, val in zip((0.13, 0.36, 0.59), t["anchor_lbl"], ("null", "$\\emptyset$", "N"), strict=False):
        axR.scatter([x], [cy["circ"]], s=130, facecolors="#ffffff", edgecolors="#888888", linewidths=0.9, linestyle="--", zorder=3)
        axR.text(x, cy["circ"], val, ha="center", va="center", fontsize=5.8, color="#666666", zorder=4)
        axR.text(x, cy["lbl"], lbl, ha="center", va="center", fontsize=6.4, color=INK)
    rbox(axR, 0.76, cy["tier"], 0.18, 0.15, NAVY, NAVY, r=0.03)
    axR.text(0.85, cy["tier"] + 0.110, t["tier"], ha="center", va="center", fontsize=6.4, color="#ffffff")
    axR.text(0.85, cy["tier"] + 0.050, "D", ha="center", va="center", fontsize=13, weight="bold", color="#ffffff")

    # gauges: credibility bands (20, 45) and popularity bands (30, 55) from the tier grid
    def gauge(y, cuts, bands, val, lbl):
        gx, gw = 0.06, 0.62
        shades = ("#dbe8f2", "#b3cde0", "#8db4cf")
        for (a, b), c, name in zip(zip((0, *cuts), (*cuts, 100), strict=False), shades, bands, strict=False):
            axR.add_patch(mpatches.Rectangle((gx + gw * a / 100, y), gw * (b - a) / 100, 0.045, color=c, linewidth=0))
            axR.text(gx + gw * (a + b) / 200, y + 0.0225, name, ha="center", va="center", fontsize=5.6, color=INK)
        axR.add_patch(mpatches.Rectangle((gx, y), gw, 0.045, fill=False, edgecolor=NAVY, linewidth=0.5))
        # Compact: a smaller pointer, lowered so its tip still meets the top of the bar.
        axR.scatter([gx + gw * val / 100], [y + (0.058 if compact else 0.065)], marker="v", s=14 if compact else 32,
                    color=ORANGE, edgecolors=INK, linewidths=0.4, zorder=4)
        axR.text(0.71, y + 0.0225, lbl, va="center", fontsize=6.4, weight="bold", color=INK)
    gauge(cy["risk"], (20, 45), t["risk_bands"], rec["risk"], t["risk_lbl"])
    gauge(cy["pop"], (30, 55), t["pop_bands"], rec["popularity"], t["pop_lbl"])

    plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    plt.savefig(f"{OUT}/fig1-example{t['suffix']}.pdf", bbox_inches="tight"); plt.close()


def fig2(t):
    # main path (5 boxes) on the top row; anchors branch on the bottom row feeding validation only
    # single-column figure: boxes sized to their text, minimal margins
    fig, ax = plt.subplots(figsize=(3.35, 1.0))
    ax.axis("off")
    bw, bh, gap = 1.0, 0.46, 0.2
    n = len(t["pipe"])
    total = n * bw + (n - 1) * gap
    x0 = -total / 2
    ax.set_xlim(x0 - 0.05, -x0 + 0.05); ax.set_ylim(-1.0, 0.26)  # box pad=0.02 + stroke must sit inside the limits

    def box(x, y, text, fc=LIGHT, ec=NAVY, ls="-", w=bw, h=bh):
        ax.add_patch(mpatches.FancyBboxPatch((x, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
                                             linewidth=0.8, edgecolor=ec, facecolor=fc, linestyle=ls))
        ax.text(x + w / 2, y, text, ha="center", va="center", fontsize=5.6, color="#0b2942", linespacing=1.1)

    def arrow(p, q, ls="-"):
        ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=7, linewidth=0.8, color=NAVY, linestyle=ls,
                                     shrinkA=0, shrinkB=0))

    xs = [x0 + i * (bw + gap) for i in range(n)]
    for i, s in enumerate(t["pipe"]):
        box(xs[i], 0, s)
        if i < n - 1:
            arrow((xs[i] + bw + 0.02, 0), (xs[i + 1] - 0.02, 0))

    # held-out branch: seed list -> anchors -> validation <- tier grid
    ya, ha = -0.78, 0.36
    wa = 1.55
    xa, xv = xs[1] - 0.15, xs[3] - 0.4
    box(xa, ya, t["pipe_anchor"], fc="#fff4e6", ec=ORANGE, ls="--", w=wa, h=ha)
    box(xv, ya, t["pipe_valid"], fc="#fff4e6", ec=ORANGE, ls="--", w=wa, h=ha)
    ax.plot([xs[0] + bw / 2] * 2, [-bh / 2 - 0.02, ya], color=NAVY, linewidth=0.8)   # seed list down
    arrow((xs[0] + bw / 2, ya), (xa - 0.02, ya))                                    # into anchors
    arrow((xa + wa + 0.02, ya), (xv - 0.02, ya), ls="--")                           # anchors -> validation
    ax.plot([xs[4] + bw / 2] * 2, [-bh / 2 - 0.02, ya], color=NAVY, linewidth=0.8)   # tier grid down
    arrow((xs[4] + bw / 2, ya), (xv + wa + 0.02, ya))                               # into validation
    ax.text((xa + wa + xv) / 2, ya + ha / 2 + 0.04, t["pipe_note"], ha="center", va="bottom", fontsize=4.9,
            color="#8a4b00", style="italic")

    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    plt.savefig(f"{OUT}/fig2-pipeline{t['suffix']}.pdf", bbox_inches="tight"); plt.close()


def fig3(t):
    # Compact mode draws the scatter at its print width (0.72 of a column) so the labels keep
    # the point sizes set below instead of being scaled down by LaTeX.
    compact = t.get("fig3_compact", False)
    fig, ax = plt.subplots(figsize=(2.41, 1.66) if compact else (3.35, 2.25))
    for otype, (color, marker) in type_style.items():
        xs = [r["risk"] for r in records if r["organiser_type"] == otype]
        ys = [r["popularity"] for r in records if r["organiser_type"] == otype]
        ax.scatter(xs, ys, s=11, color=color, marker=marker, label=f"{otype} ({len(xs)})", alpha=0.85, linewidths=0)
    for xv in (20, 45):
        # Compact: stop the band lines at y = 96 so they do not run through the legend.
        ax.axvline(xv, ymax=(96 + 3) / 121 if compact else 1, color="#999999", linewidth=0.5, linestyle=":", zorder=0)
    for yv in (30, 55):
        ax.axhline(yv, color="#999999", linewidth=0.5, linestyle=":", zorder=0)
    ax.set_xlabel(t["x_risk"], fontsize=7.5); ax.set_ylabel(t["y_pop"], fontsize=7.5)
    ax.set_xlim(-3, 103); ax.set_ylim(-3, 103)
    ax.tick_params(labelsize=6.5)
    ax.legend(fontsize=6, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.02), ncol=3,
              columnspacing=0.7, handletextpad=0.2, borderaxespad=0)
    ax.set_ylim(-3, 118)
    ax.set_yticks(range(0, 101, 20))
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    plt.tight_layout(pad=0.2)
    plt.savefig(f"{OUT}/fig3-scatter{t['suffix']}.pdf", bbox_inches="tight"); plt.close()


def fig4(t):
    tiers = ["S", "A", "A$-$", "B+", "B", "B$-$", "C", "C$-$", "D"]
    whole = [20, 69, 3, 13, 19, 23, 6, 16, 24]   # n=193, Table II
    vn = [14, 8, 0, 7, 4, 5, 3, 3, 9]            # n=53, Table V
    assert sum(whole) == 193 and sum(vn) == 53
    wp = [c / 193 * 100 for c in whole]; vp = [c / 53 * 100 for c in vn]
    fig, ax = plt.subplots(figsize=(3.35, 1.7))
    x = range(len(tiers)); w = 0.38
    ax.bar([i - w / 2 for i in x], wp, width=w, label=t["all"], color=NAVY)
    ax.bar([i + w / 2 for i in x], vp, width=w, label=t["vn"], color=ORANGE, hatch="//")
    ax.set_xticks(list(x)); ax.set_xticklabels(tiers, fontsize=7.5)
    ax.set_ylabel(t["share"], fontsize=7.5)
    if t.get("tier_axis"): ax.set_xlabel(t["tier_axis"], fontsize=7.5)
    ax.tick_params(axis="y", labelsize=6.5)
    ax.legend(fontsize=6.2, frameon=False, loc="upper right")
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    plt.tight_layout(pad=0.2)
    plt.savefig(f"{OUT}/fig4-vn-tier{t['suffix']}.pdf", bbox_inches="tight"); plt.close()


for lang, t in T.items():
    fig1(t); fig2(t); fig3(t); fig4(t)
    print("wrote", lang)
