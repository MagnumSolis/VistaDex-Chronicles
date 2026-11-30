#!/usr/bin/env python3
"""Figures 2 and 3 of the paper, at their final printed width.

    python3 paper/scripts/make_figures.py <dir outside the repo> --width 5.95   # manuscript (submission)
    python3 paper/scripts/make_figures.py <dir outside the repo> --width 7.0    # sigconf full width (preview)

Reads <dir>/analysis/fig_pairs.csv, fig_votes.csv, fig_prefs.csv (written by stats.py). Writes only rendered,
aggregate figures: paper/figures/fig-confidence-<w>.pdf/.png and fig-votes-prefs-<w>.pdf/.png (<w> = 595 or 700).
LaTeX includes them at natural size (no scaling), so the 8 pt text prints at 8 pt.

Encoding, the same in every figure: chatbot = #E69F00 (orange, circles), VistaDex = #0B3B2C (deep green, squares);
series are labelled directly in ink. Claim statuses carry the product's status hue only as a small tag beside
their written label. Votes and preferences use neutral ink tones.
"""
import sys, os, argparse, glob
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from matplotlib.patches import Rectangle
from scipy import stats

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from libertine_ttf import convert_all

ap = argparse.ArgumentParser()
ap.add_argument("dir"); ap.add_argument("--width", type=float, default=5.95)
args = ap.parse_args()
A = f"{args.dir}/analysis"
W = args.width
TAG = f"{round(W * 100):d}"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")
for f in glob.glob(os.path.join(convert_all(f"{args.dir}/fonts"), "*.ttf")):
    fm.fontManager.addfont(f)

INK, MUTED, GRID, PAPER = "#0B2E22", "#45584C", "#D5DCCB", "#FFFFFF"
CHAT, VD = "#E69F00", "#0B3B2C"
STATUS = {"confirmed": "#084BC9", "disputed": "#705713", "unverified": "#661A58", "contradicted": "#661812"}
VOTE = {"agree": "#2E3B33", "not_sure": "#C9CFC3", "disagree": "#7F8A82"}
VOTE_TXT = {"agree": "white", "not_sure": INK, "disagree": "white"}
plt.rcParams.update({
    "font.family": "LibertineFig", "font.size": 8, "pdf.fonttype": 42, "axes.titlesize": 8.5, "axes.titleweight": "bold",
    "axes.titlelocation": "left", "axes.titlepad": 5, "axes.labelsize": 8, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
    "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK,
    "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6, "xtick.major.width": 0.6,
    "ytick.major.width": 0.6, "xtick.major.size": 2.5, "ytick.major.size": 2.5, "legend.frameon": False,
    "savefig.dpi": 300, "figure.dpi": 100,
})
MINUS = "−"
fmt = lambda x, d=0: (f"{x:+.{d}f}").replace("-", MINUS)


def save(fig, name):
    for ext in ["pdf", "png"]:
        fig.savefig(f"{OUT}/{name}-{TAG}.{ext}", facecolor=PAPER)
    plt.close(fig)


def ci_mean(x):
    x = np.asarray(x, float)
    h = stats.t.ppf(.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return x.mean(), x.mean() - h, x.mean() + h


P = pd.read_csv(f"{A}/fig_pairs.csv")
n = len(P)

# ------------------------------------------------------------------ layout helpers (inches)
K = W / 5.95          # horizontal stretch for the wider build; type and heights stay fixed


def axes_in(fig, x0, y0, w, h, H):
    return fig.add_axes([x0 * K / W, y0 / H, w * K / W, h / H])


def title_in(fig, x0, H, letter, text):
    fig.text(x0 * K / W, 1 - 0.06 / H, letter, fontsize=8.5, weight="bold", va="top", ha="left")
    fig.text((x0 + 0.13) * K / W, 1 - 0.06 / H, text, fontsize=8.5, weight="bold", va="top", ha="left", linespacing=1.05)


# ------------------------------------------------------------------ Figure 2: confidence
H2 = 2.25
fig = plt.figure(figsize=(W, H2))
AY, AH = 0.50, 1.25              # axes bottom and height (in)
axA1 = axes_in(fig, 0.42, AY, 0.80, AH, H2); axA2 = axes_in(fig, 1.30, AY, 0.80, AH, H2)
axB = axes_in(fig, 2.74, AY, 1.22, AH, H2); axC = axes_in(fig, 4.88, AY, 1.0, AH, H2)
rng = np.random.default_rng(1)
for ax, tool, col, mk in [(axA1, "chatbot", CHAT, "o"), (axA2, "vistadex", VD, "s")]:
    pre, post = P[f"{tool}_pre"].values.astype(float), P[f"{tool}_post"].values.astype(float)
    jit = rng.uniform(-1.2, 1.2, n)
    for a, b, j in zip(pre, post, jit):
        ax.plot([0, 1], [a + j, b + j], color=col, lw=0.6, alpha=0.45, solid_capstyle="round", zorder=2)
    m0, l0, h0 = ci_mean(pre); m1, l1, h1 = ci_mean(post)
    ax.fill_between([0, 1], [l0, l1], [h0, h1], color=col, alpha=0.18, lw=0, zorder=1)
    ax.plot([0, 1], [m0, m1], color=col, lw=2.2, zorder=3, solid_capstyle="round")
    ax.plot([0, 1], [m0, m1], mk, color=col, ms=4.5, mec="white", mew=0.8, zorder=4)
    ax.text(1.07, m1, f"{m1:.0f}", va="center", ha="left", fontsize=7.5, color=INK)
    ax.text(-0.07, m0, f"{m0:.0f}", va="center", ha="right", fontsize=7.5, color=INK)
    ax.set_xlim(-0.36, 1.36); ax.set_ylim(-2, 102)
    ax.set_xticks([0, 1]); ax.set_xticklabels(["before", "after"])
    ax.text(0.5, 1.02, "Chatbot" if tool == "chatbot" else "VistaDex", transform=ax.transAxes, ha="center", va="bottom", fontsize=8, color=INK)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.grid(axis="y", color=GRID, lw=0.5); ax.set_axisbelow(True)
axA1.set_ylabel("Confidence in the idea (0–100)")
axA2.tick_params(labelleft=False); axA2.spines["left"].set_visible(False); axA2.tick_params(axis="y", length=0)
title_in(fig, 0.02, H2, "a", "The chatbot lowered confidence;\nVistaDex did not, on average")

# (b) prior trust in AI chatbots vs change
for tool, col, mk, dy in [("chatbot", CHAT, "o", -0.12), ("vistadex", VD, "s", 0.12)]:
    x = P.ai_trust.values.astype(float); y = P[f"{tool}_delta"].values.astype(float)
    axB.scatter(x + dy, y, s=13, marker=mk, color=col, edgecolor="white", linewidth=0.6, zorder=3)
    b1, b0 = np.polyfit(x, y, 1)
    xs = np.array([x.min() - 0.3, 7.3])
    axB.plot(xs, b0 + b1 * xs, color=col, lw=1.6, zorder=2)
    rho = stats.spearmanr(x, y).statistic
    name = "Chatbot" if tool == "chatbot" else "VistaDex"
    axB.text(7.5, b0 + b1 * 7.3, f"{name}\nρ = {rho:.2f}".replace("-", MINUS), fontsize=7.5, va="center", ha="left", color=INK, linespacing=1.0, clip_on=False)
axB.axhline(0, color=MUTED, lw=0.6, ls=(0, (2, 2)), zorder=1)
axB.set_xlim(0.5, 7.4); axB.set_xticks(range(1, 8)); axB.set_ylim(-52, 42)
axB.set_xlabel("Trust in AI chatbots before the study (1–7)")
axB.set_ylabel("Change in confidence (after − before)")
axB.grid(axis="y", color=GRID, lw=0.5); axB.set_axisbelow(True)
title_in(fig, 2.30, H2, "b", "The chatbot's effect grew\nwith prior trust in AI")

# (c) VistaDex change by whether the evidence was opened
groups = [(False, "Not opened"), (True, "Opened")]
for i, (flag, lab) in enumerate(groups):
    y = P.vistadex_delta[P.inspected == flag].values.astype(float)
    xs = np.zeros(len(y)); seen = {}
    for k, v in enumerate(y):
        c = seen.get(v, 0); seen[v] = c + 1
        xs[k] = ((c + 1) // 2) * 0.09 * (1 if c % 2 else -1)
    axC.scatter(i + xs - 0.13, y, s=13, marker="s", color=VD, edgecolor="white", linewidth=0.6, zorder=3)
    m, lo, hi = ci_mean(y)
    axC.errorbar(i + 0.22, m, yerr=[[m - lo], [hi - m]], fmt="o", color=INK, ms=4, capsize=2.5, lw=1.0, zorder=4)
    axC.text(i + 0.33, m, fmt(m), va="center", ha="left", fontsize=7.5)
axC.axhline(0, color=MUTED, lw=0.6, ls=(0, (2, 2)), zorder=1)
axC.set_xticks([0, 1]); axC.set_xticklabels([f"{lab}\n(n = {int((P.inspected == f).sum())})" for f, lab in groups])
axC.set_xlim(-0.45, 1.6); axC.set_ylim(-52, 42)
axC.set_ylabel("Change after VistaDex")
axC.grid(axis="y", color=GRID, lw=0.5); axC.set_axisbelow(True)
title_in(fig, 4.44, H2, "c", "Evidence openers became\nless confident")
save(fig, "fig-confidence")

# ------------------------------------------------------------------ Figure 3: labels and preferences
V = pd.read_csv(f"{A}/fig_votes.csv").set_index("claim_status")
PR = pd.read_csv(f"{A}/fig_prefs.csv")
SHORT = {"pref_honesty": "Honest about uncertainty", "pref_accuracy": "More accurate", "pref_overall": "Helped more overall",
         "pref_decision": "Better for deciding", "pref_risks": "Showed the risks", "pref_evidence": "Better evidence"}
PR["margin"] = PR.vd - PR.cb
PR = PR.sort_values(["margin", "vd"], ascending=[True, True]).reset_index(drop=True)
H3 = 1.92
fig = plt.figure(figsize=(W, H3))
BY, BH = 0.40, 1.04
ax1 = axes_in(fig, 0.86, BY, 1.72, BH, H3); ax2 = axes_in(fig, 4.12, BY, 1.0, BH, H3)
order = ["confirmed", "disputed", "unverified", "contradicted"]
for i, s in enumerate(order[::-1]):
    row = V.loc[s]; tot = row.sum(); left = 0
    for v in ["agree", "not_sure", "disagree"]:
        w = 100 * row[v] / tot
        if w > 0:
            ax1.barh(i, w - 0.8, left=left + 0.4, height=0.64, color=VOTE[v], lw=0)
            if w >= 8:
                ax1.text(left + w / 2, i, f"{w:.0f}", ha="center", va="center", fontsize=7.5, color=VOTE_TXT[v])
        left += w
    ax1.add_patch(Rectangle((-0.055, i - 0.15), 0.035, 0.30, transform=ax1.get_yaxis_transform(), color=STATUS[s], clip_on=False, lw=0))
    ax1.text(-0.08, i, s.capitalize(), ha="right", va="center", transform=ax1.get_yaxis_transform(), fontsize=8)
    ax1.text(1.03, i, f"{int(tot)}", ha="left", va="center", transform=ax1.get_yaxis_transform(), fontsize=7.5, color=MUTED)
ax1.text(1.03, 3.5, "votes", ha="left", va="bottom", transform=ax1.get_yaxis_transform(), fontsize=7, color=MUTED)
ax1.set_yticks([]); ax1.spines["left"].set_visible(False)
ax1.set_xlim(0, 100); ax1.set_xticks([0, 25, 50, 75, 100])
ax1.set_ylim(-0.5, 3.5)
ax1.set_xlabel("Share of votes on the claim's label (%)")
# legend row above the bars
lx = 0.0
for v, lab in [("agree", "agree"), ("not_sure", "not sure"), ("disagree", "disagree")]:
    ax1.add_patch(Rectangle((lx, 1.05), 0.045, 0.075, transform=ax1.transAxes, color=VOTE[v], clip_on=False, lw=0))
    ax1.text(lx + 0.06, 1.085, lab, transform=ax1.transAxes, fontsize=7.5, va="center", ha="left")
    lx += 0.06 + 0.075 + len(lab) * 0.035
title_in(fig, 0.02, H3, "a", "Agreement followed the label:\nhighest for confirmed claims")

for i, r in PR.iterrows():
    ax2.barh(i, -r.cb, height=0.6, color=CHAT, lw=0)
    ax2.barh(i, r.vd, height=0.6, color=VD, lw=0)
    ax2.text(-r.cb - 0.5, i, f"{r.cb}", ha="right", va="center", fontsize=7.5)
    ax2.text(r.vd + 0.5, i, f"{r.vd}", ha="left", va="center", fontsize=7.5)
    hp = r.holm
    hs = "<.001" if hp < .001 else ((f"{hp:.3f}" if hp < .01 else f"{hp:.2f}").lstrip("0") if hp < 1 else "1")
    ax2.text(1.26, i, hs, ha="center", va="center", transform=ax2.get_yaxis_transform(), fontsize=7.5)
    ax2.text(1.55, i, f"{r.same}", ha="center", va="center", transform=ax2.get_yaxis_transform(), fontsize=7.5, color=MUTED)
ax2.text(1.26, len(PR) - 0.4, "Holm p", ha="center", va="bottom", transform=ax2.get_yaxis_transform(), fontsize=7, color=MUTED)
ax2.text(1.55, len(PR) - 0.4, "same", ha="center", va="bottom", transform=ax2.get_yaxis_transform(), fontsize=7, color=MUTED)
ax2.axvline(0, color=INK, lw=0.7)
ax2.set_yticks(np.arange(len(PR))); ax2.set_yticklabels([SHORT[c] for c in PR.col], fontsize=8, color=INK); ax2.tick_params(axis="y", length=0, pad=10)
ax2.spines["left"].set_visible(False)
ax2.set_xlim(-7, 19); ax2.set_xticks([-5, 0, 5, 10, 15]); ax2.set_xticklabels(["5", "0", "5", "10", "15"])
ax2.set_ylim(-0.55, len(PR) - 0.4)
ax2.text(-0.8, len(PR) - 0.35, "Chatbot", ha="right", va="bottom", fontsize=7.5)
ax2.text(0.8, len(PR) - 0.35, "VistaDex", ha="left", va="bottom", fontsize=7.5)
npref = int(PR.vd.iloc[0] + PR.cb.iloc[0] + PR.same.iloc[0])
ax2.set_xlabel(f"Participants choosing each (n = {npref})")
title_in(fig, 2.92, H3, "b", "VistaDex was chosen as more\nhonest about uncertainty")
save(fig, "fig-votes-prefs")
print("wrote", f"fig-confidence-{TAG}", f"fig-votes-prefs-{TAG}")
