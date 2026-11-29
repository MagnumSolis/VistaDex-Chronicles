#!/usr/bin/env python3
"""Figures for the paper from the analysis tables.

    python3 paper/scripts/make_figures.py <analysis dir outside the repo>

<analysis dir> is the --out folder of analysis/study_analysis.mjs (paired.csv, votes.csv, comparison.csv) plus
deep_runs.csv and profile_trust.csv from paper/scripts/deep_analysis.py.
Participant data stays outside the repository; only the rendered, aggregate figures are written to
paper/figures/. Colours: ink and the brand-green ramp only (no status hues for votes or preferences).
"""
import sys, os
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

A = sys.argv[1]
# session_id,ai_trust per participant (from participant_profile events), written by the deep analysis
PROFILE = f"{A}/profile_trust.csv"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")
INK, G2, G3, G4, PAPER = "#0B2E22", "#2E6B4D", "#9DBF7A", "#D9E4C8", "#F9FBF4"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": INK, "axes.labelcolor": INK,
                     "xtick.color": INK, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False})

p = pd.read_csv(f"{A}/paired.csv"); cp = p[p.complete == True]
v = pd.read_csv(f"{A}/votes.csv"); c = pd.read_csv(f"{A}/comparison.csv"); c = c[c.both == True]

# Figure 2: (a) mean confidence before -> after per tool, (b) change vs prior trust in AI chatbots,
# (c) VistaDex change with and without inspecting the evidence (deep_runs.csv from the deep analysis)
import json
from scipy import stats
VD, CB = INK, G3
fig, (b1, b2, b3) = plt.subplots(1, 3, figsize=(7.0, 2.25), gridspec_kw={"width_ratios": [0.9, 1.15, 0.9]})
for k, col, lab, off in [("chatbot", CB, "AI chatbot", -0.03), ("vistadex", VD, "VistaDex", 0.03)]:
    m = [cp[f"{k}_pre"].mean(), cp[f"{k}_post"].mean()]
    se = [cp[f"{k}_pre"].std() / np.sqrt(len(cp)) * 1.96, cp[f"{k}_post"].std() / np.sqrt(len(cp)) * 1.96]
    b1.errorbar([0 + off, 1 + off], m, yerr=se, color=col, marker="o", ms=5, lw=2, capsize=3, label=lab)
    b1.text(1.08, m[1], f"{m[1]:.0f}", va="center", fontsize=7, color=INK)
b1.set_xticks([0, 1], ["Before", "After"]); b1.set_xlim(-0.3, 1.35); b1.set_ylim(25, 70); b1.set_ylabel("Confidence in the idea (0-100)")
b1.legend(frameon=False, fontsize=6.5, loc="lower left"); b1.set_title("(a) Mean confidence, 95% CI", fontsize=8, loc="left", color=INK)
prof = {}
for line in [l for l in open(PROFILE).read().splitlines() if l]:
    sid, tr = line.split(","); prof[sid] = int(tr)
cp2 = cp.assign(ai=cp.sessions.astype(str).str.split(";").str[0].map(prof))
rng = np.random.default_rng(5)
for k, col, mk, lab in [("chatbot", CB, "o", "AI chatbot"), ("vistadex", VD, "s", "VistaDex")]:
    x = cp2.ai + rng.uniform(-0.12, 0.12, len(cp2)); y = cp2[f"{k}_delta"]
    b2.scatter(x, y, s=12, color=col, marker=mk, label=lab, zorder=2, edgecolor=INK if k == "chatbot" else "none", linewidth=0.3)
    fit = np.polyfit(cp2.ai, y, 1); xs = np.array([cp2.ai.min(), cp2.ai.max()]); b2.plot(xs, np.polyval(fit, xs), color=col, lw=1.6, ls="-" if k == "chatbot" else "--")
    r = stats.spearmanr(cp2.ai, y); b2.text(0.98, 0.97 if k == "chatbot" else 0.86, f"{lab}: ρ = {r.statistic:+.2f}", transform=b2.transAxes, ha="right", va="top", fontsize=6.5, color=INK)
b2.axhline(0, color=INK, lw=0.6, ls=":"); b2.set_xlabel("Prior trust in AI chatbots (1-7)"); b2.set_ylabel("Confidence change")
b2.set_title("(b) Change vs prior trust in AI", fontsize=8, loc="left", color=INK)
R = pd.read_csv(f"{A}/deep_runs.csv"); j = cp.merge(R[["run", "sources_or_link"]], left_on="vistadex_runId", right_on="run")
for i, (lab, g) in enumerate([("Did not open", j[~j.sources_or_link]), ("Opened evidence", j[j.sources_or_link])]):
    x = i + rng.uniform(-0.1, 0.1, len(g)); b3.scatter(x, g.vistadex_delta, s=12, color=VD if i else G3, edgecolor=INK, linewidth=0.3, zorder=2)
    b3.plot([i - 0.22, i + 0.22], [g.vistadex_delta.mean()] * 2, color=INK, lw=2)
    b3.text(i, 41, f"mean {g.vistadex_delta.mean():+.0f}\nn = {len(g)}", ha="center", fontsize=6.5, color=INK)
b3.axhline(0, color=INK, lw=0.6, ls=":"); b3.set_xticks([0, 1], ["Did not\nopen", "Opened\nevidence"]); b3.set_xlim(-0.5, 1.5); b3.set_ylim(-50, 55)
b3.set_ylabel("VistaDex confidence change"); b3.set_title("(c) Opening the evidence", fontsize=8, loc="left", color=INK)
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
