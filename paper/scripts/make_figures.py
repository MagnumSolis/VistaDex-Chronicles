#!/usr/bin/env python3
"""Figures for the paper from the analysis tables.

    python3 paper/scripts/make_figures.py <analysis dir outside the repo>

<analysis dir> is the --out folder of analysis/study_analysis.mjs (paired.csv, votes.csv, comparison.csv).
Participant data stays outside the repository; only the rendered, aggregate figures are written to
paper/figures/. Colours: ink and the brand-green ramp only (no status hues for votes or preferences).
"""
import sys, os
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

A = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")
INK, G2, G3, G4, PAPER = "#0B2E22", "#2E6B4D", "#9DBF7A", "#D9E4C8", "#F9FBF4"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": INK, "axes.labelcolor": INK,
                     "xtick.color": INK, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False})

p = pd.read_csv(f"{A}/paired.csv"); cp = p[p.complete == True]
v = pd.read_csv(f"{A}/votes.csv"); c = pd.read_csv(f"{A}/comparison.csv"); c = c[c.both == True]

# Figure 2: confidence change per participant, chatbot vs VistaDex (paired lines)
fig, ax = plt.subplots(figsize=(3.3, 2.3))
x = np.array([0, 1]); rng = np.random.default_rng(3)
for _, r in cp.iterrows():
    j = rng.uniform(-0.04, 0.04)
    ax.plot(x + j, [r.chatbot_delta, r.vistadex_delta], color=G3, lw=0.8, zorder=1)
    ax.scatter(x + j, [r.chatbot_delta, r.vistadex_delta], s=10, color=G2, zorder=2,
               marker="o" if str(r.vistadex_preMoved) != "False" else "x")
for i, k in enumerate(["chatbot_delta", "vistadex_delta"]):
    m = cp[k].median(); ax.plot([i - 0.18, i + 0.18], [m, m], color=INK, lw=2.2, zorder=3)
ax.axhline(0, color=INK, lw=0.6, ls=":")
ax.set_xticks(x, ["AI chatbot", "VistaDex"]); ax.set_xlim(-0.4, 1.4)
ax.set_ylabel("Confidence change\n(after − before, 0–100 scale)")
fig.tight_layout(); fig.savefig(f"{OUT}/fig-confidence.pdf"); fig.savefig(f"{OUT}/fig-confidence.png", dpi=300); plt.close(fig)

# Figure 3: (a) agreement by claim status, (b) preferences
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.0, 2.0), gridspec_kw={"width_ratios": [1, 1.15]})
cl = v[v["item"] == "claim"]; order = ["contradicted", "disputed", "unverified", "confirmed"]
for i, s in enumerate(order):
    sub = cl[cl.claim_status == s]; n = len(sub); left = 0
    for lab, col in [("agree", INK), ("not_sure", G3), ("disagree", G4)]:
        w = (sub.vote == lab).mean() * 100
        a1.barh(i, w, left=left, color=col, edgecolor=PAPER, height=0.62)
        if w >= 12: a1.text(left + w / 2, i, f"{w:.0f}%", ha="center", va="center", color=PAPER if col == INK else INK, fontsize=7)
        left += w
    a1.text(103, i, f"n={n}", va="center", fontsize=7)
a1.set_yticks(range(4), [s.capitalize() for s in order]); a1.set_xlim(0, 120); a1.set_xlabel("Share of claim votes (%)")
a1.set_title("(a) Agreement with the report's status", fontsize=8, loc="left", color=INK)
a1.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=k) for k in (INK, G3, G4)], labels=["Agree", "Not sure", "Disagree"],
          ncol=3, fontsize=6.5, frameon=False, loc="upper center", bbox_to_anchor=(0.45, -0.32))
qs = [("pref_honesty", "Honest about uncertainty"), ("pref_accuracy", "More accurate"), ("pref_overall", "Helped more overall"),
      ("pref_risks", "Showed the risks"), ("pref_decision", "Better for deciding"), ("pref_evidence", "Better evidence")]
for i, (k, lab) in enumerate(qs):
    vc = c[k].value_counts(); vd, cb, sm = vc.get("vistadex", 0), vc.get("chatbot", 0), vc.get("same", 0)
    a2.barh(i, -cb, color=G3, height=0.62); a2.barh(i, vd, color=INK, height=0.62)
    a2.text(vd + 0.3, i, f"{vd}", va="center", fontsize=7); a2.text(-cb - 0.3, i, f"{cb}", va="center", ha="right", fontsize=7)
    a2.text(19.5, i, f"same {sm}", va="center", fontsize=6.5, color=INK)
a2.set_yticks(range(len(qs)), [l for _, l in qs]); a2.invert_yaxis(); a2.set_xlim(-8, 23); a2.axvline(0, color=INK, lw=0.6)
a2.set_xticks([-5, 0, 5, 10, 15], ["5", "0", "5", "10", "15"]); a2.set_xlabel("← AI chatbot      participants      VistaDex →")
a2.set_title("(b) Which tool did better? (n = 18)", fontsize=8, loc="left", color=INK)
fig.tight_layout(); fig.savefig(f"{OUT}/fig-votes-prefs.pdf"); fig.savefig(f"{OUT}/fig-votes-prefs.png", dpi=300); plt.close(fig)
print("figures written to", os.path.abspath(OUT))
