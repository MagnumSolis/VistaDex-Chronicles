#!/usr/bin/env python3
"""Every number the paper quotes, computed from the export, written as LaTeX macros.

    python3 paper/scripts/stats.py <dir outside the repo>

<dir> holds data/events.json, data/comparisons.json, data/traces.json, data/snapshot.txt (the Research Console
export) and analysis/ (the --out folder of analysis/study_analysis.mjs plus the CSVs of deep_analysis.py).
Writes, inside the repo, only aggregates: paper/generated/numbers.tex (one \\newcommand per number),
paper/generated/table1.tex, paper/generated/robustness.tex and paper/generated/numbers.json. Per-participant
values needed by the figures go to <dir>/analysis/fig_*.csv, outside the repo.

Inclusion: complete pairs; TEST codes excluded (by the console code); study version kept as a column.
Pre-specified tests (docs/STUDY-PROTOCOL.md section 7) are H1, the secondary family (Holm), the order check,
H2 counts, the H3 table, H4 as an association and the six preferences (sign tests; Holm here). The rest is
exploratory and labelled so in the paper.
"""
import json, sys, os, itertools, collections, warnings
import numpy as np, pandas as pd
from scipy import stats

warnings.filterwarnings("ignore")
S = sys.argv[1]
A = f"{S}/analysis"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "generated")
os.makedirs(OUT, exist_ok=True)
RNG_SEED, BOOT = 1, 10000

ev = json.load(open(f"{S}/data/events.json"))
comp = json.load(open(f"{S}/data/comparisons.json"))
traces = json.load(open(f"{S}/data/traces.json"))
snapshot = open(f"{S}/data/snapshot.txt").read().strip()
TEST = {e["session_id"] for e in ev if e["type"] == "participant_registered" and str(e["payload"].get("code", "")).upper().startswith("TEST")}
ev_all = ev
ev = [e for e in ev if e["session_id"] not in TEST]
summ = json.load(open(f"{A}/summary.json"))
p = pd.read_csv(f"{A}/paired.csv")
cp = p[p.complete == True].copy().reset_index(drop=True)
runs = pd.read_csv(f"{A}/deep_runs.csv")
resp = pd.read_csv(f"{A}/deep_responsiveness.csv")
cmpc = pd.read_csv(f"{A}/comparison.csv")
votes = pd.read_csv(f"{A}/votes.csv")

N = {}          # macro name -> formatted string
J = {}          # the same numbers, raw, for numbers.json


def put(name, value, fmt=None):
    assert name.isalpha(), name
    J[name] = value if not isinstance(value, (np.floating, np.integer)) else value.item()
    if fmt is None:
        s = str(value)
    elif fmt == "p":
        s = fmt_p(value)
    else:
        s = format(value, fmt)
    s = s.replace("$-$", "-").replace("$+$", "+")
    N[name] = s.replace("-", "\\ensuremath{-}").replace("+", "\\ensuremath{+}")


def fmt_p(x):
    if x < .001:
        return "<.001"
    s = f"{x:.3f}" if x < .01 else f"{x:.2f}" if x >= .1 else f"{x:.3f}"
    return s.lstrip("0") if not s.startswith("1") else "1"


def sgn(x, d=0):
    s = f"{x:+.{d}f}"
    return s.replace("-", "$-$").replace("+", "$+$")


# ---------------- tests ----------------
def wilcoxon_exact(d):
    """Two-sided exact Wilcoxon signed-rank (zeros dropped, mid-ranks), by full enumeration of sign flips.
    Matches worker/src/research-join.js for n <= 25. Returns n, W+, W-, p, matched-pairs rank-biserial r."""
    d = np.asarray([x for x in d if x != 0], float)
    n = len(d)
    if n == 0:
        return dict(n=0, wp=0, wm=0, p=1.0, r=0.0)
    rk = stats.rankdata(np.abs(d))
    wp, wm = rk[d > 0].sum(), rk[d < 0].sum()
    tot = rk.sum()
    obs = abs(wp - tot / 2)
    if n <= 20:
        cnt = 0
        signs = np.array(list(itertools.product([0, 1], repeat=n)))
        W = signs @ rk
        cnt = np.sum(np.abs(W - tot / 2) >= obs - 1e-9)
        pv = cnt / len(W)
    else:
        pv = stats.wilcoxon(d).pvalue
    return dict(n=n, wp=wp, wm=wm, p=float(pv), r=float((wp - wm) / tot))


def rb(d):
    d = np.asarray([x for x in d if x != 0], float)
    if len(d) == 0:
        return 0.0
    rk = stats.rankdata(np.abs(d))
    return (rk[d > 0].sum() - rk[d < 0].sum()) / rk.sum()


def boot_ci(f, *arrays, paired=True):
    rng = np.random.default_rng(RNG_SEED)
    out = []
    if paired:
        n = len(arrays[0])
        for _ in range(BOOT):
            i = rng.integers(0, n, n)
            out.append(f(*[np.asarray(a)[i] for a in arrays]))
    else:
        for _ in range(BOOT):
            out.append(f(*[np.asarray(a)[rng.integers(0, len(a), len(a))] for a in arrays]))
    out = np.array(out, float)
    out = out[~np.isnan(out)]
    return np.percentile(out, [2.5, 97.5])


def cliffs(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(np.mean(np.sign(a[:, None] - b[None, :])))


def holm(ps):
    ps = np.asarray(ps, float)
    o = np.argsort(ps)
    adj = np.empty_like(ps)
    m = len(ps)
    run = 0
    for k, i in enumerate(o):
        run = max(run, (m - k) * ps[i])
        adj[i] = min(1, run)
    return adj


def binom2(k, n):
    return float(stats.binomtest(k, n, .5).pvalue) if n else 1.0


def iqr(x):
    x = pd.Series(x).dropna()
    q1, q2, q3 = np.percentile(x, [25, 50, 75])
    return q2, q1, q3


def g(x):
    """Number for a table cell: integer if whole, else one decimal."""
    s = f"{x:.0f}" if abs(x - round(x)) < 1e-9 else f"{x:.1f}"
    return s.replace("-", "$-$")


# ---------------- snapshot ----------------
put("SnapshotDate", pd.Timestamp(snapshot).strftime("%-d %B %Y"))
put("NEvents", f"{len(ev_all):,}".replace(",", "{,}"))
put("NSessionsAll", len({e["session_id"] for e in ev_all}))
put("NSessions", summ["summary"]["sessions"])
put("NEnrolled", summ["summary"]["studyParticipants"])
put("NPairs", len(cp))
put("NComparisons", len(comp))
put("NTraces", len(traces))
put("NTestExcluded", summ["summary"]["excludedTestCodes"])
ts = sorted(e["ts"] for e in ev if e["type"] == "participant_registered")
put("NRegStudy", sum(1 for e in ev if e["type"] == "participant_registered" and e["payload"].get("track") == "study"))
put("NOrderCbFirst", int((cp.order == "baseline-first").sum()))
put("NOrderVdFirst", int((cp.order == "vistadex-first").sum()))
put("NFixedIdea", int((cp.idea != "own").sum()))
put("NOwnIdea", int((cp.idea == "own").sum()))
versions = sorted({str(v).split("-")[-1] for v in cp.study_version.dropna()}, key=int)
put("VersionLo", versions[0]); put("VersionHi", versions[-1])

# roles and chatbots of complete pairs
sid0 = cp.sessions.astype(str).str.split(";").str[0]
reg = {e["session_id"]: e["payload"] for e in ev if e["type"] == "participant_registered"}
prof = {e["session_id"]: e["payload"] for e in ev if e["type"] == "participant_profile"}
roles = collections.Counter(reg.get(s, {}).get("role") for s in sid0)
put("NNoRole", roles.get(None, 0)); put("NStudents", roles.get("student", 0)); put("NFounders", roles.get("founder", 0)); put("NInvestors", roles.get("investor", 0))
cpc = cmpc.set_index("code")
tools = collections.Counter(cpc.reindex(cp.code).tool.fillna("unknown"))
for k, name in [("ChatGPT", "ToolChatGPT"), ("Claude", "ToolClaude"), ("Gemini", "ToolGemini"), ("Copilot", "ToolCopilot"), ("Other", "ToolOther")]:
    put(name, tools.get(k, 0))
put("ToolUnknown", tools.get("unknown", 0))
put("NWebSearch", int((cpc.reindex(cp.code).web_search == "yes").sum()))

# runs
put("NRunsStarted", summ["summary"]["runs"]); put("NRunsDone", summ["summary"]["finishedRuns"])
durs = []
fails = 0
for e in ev:
    if e["type"] == "run_completed" and str(e["payload"].get("run_id", "")).startswith("r_"):
        durs.append(e["payload"]["duration_ms"] / 1000)
    if e["type"] == "run_failed":
        fails += 1
put("RunMedianSec", f"{np.median(durs):.0f}")
put("RunIQRLo", f"{np.percentile(durs, 25):.0f}"); put("RunIQRHi", f"{np.percentile(durs, 75):.0f}")
put("NRunsFailed", fails)
put("NRunsNoEnd", summ["summary"]["runs"] - summ["summary"]["finishedRuns"] - fails)  # neither completed nor failed in the log
put("NRunsTimeout", sum(1 for e in ev if e["type"] == "run_failed" and "240 seconds" in str(e["payload"].get("error", ""))))
st = collections.Counter()
ncl = []
for e in ev:
    if e["type"] == "run_completed" and str(e["payload"].get("run_id", "")).startswith("r_"):
        c = e["payload"].get("counts", {}); ncl.append(c.get("claims", 0)); st.update(c.get("statuses", {}))
tot_cl = sum(st.values())
put("NClaimsAll", tot_cl); put("ClaimsPerRun", f"{np.median(ncl):.0f}")
for s_, nm in [("confirmed", "PctConfirmedAll"), ("unverified", "PctUnverifiedAll"), ("contradicted", "PctContradictedAll"), ("disputed", "PctDisputedAll")]:
    put(nm, f"{100 * st[s_] / tot_cl:.0f}")
# study dates
first = min(e["ts"] for e in ev if e["type"] == "participant_registered" and e["payload"].get("track") == "study")
put("StudyStart", pd.Timestamp(first).strftime("%-d %B"))
study_sids = {e["session_id"] for e in ev if e["type"] == "participant_registered" and e["payload"].get("track") == "study"}
last = max(e["ts"] for e in ev if e["session_id"] in study_sids)
put("StudyEnd", pd.Timestamp(last).strftime("%-d %B %Y"))
gs_path = os.path.join(S, "data", "graveyard_stats.json")
if os.path.exists(gs_path):
    put("NGraveyard", f"{int(json.load(open(gs_path))['confirmed']):,}".replace(",", "{,}"))
# graveyard size at the 6 Dec export (paper/CHANGES-v4.md, section 1), to show growth between exports
put("NGraveyardSixDec", "1{,}045"); put("GraveyardSixDecDate", "6 December 2026")

# ---------------- H1 ----------------
cb, vd = cp.chatbot_delta.astype(float), cp.vistadex_delta.astype(float)
dd = vd - cb
put("ConfChatPre", f"{cp.chatbot_pre.mean():.0f}"); put("ConfChatPost", f"{cp.chatbot_post.mean():.0f}")
put("ConfVdPre", f"{cp.vistadex_pre.mean():.0f}"); put("ConfVdPost", f"{cp.vistadex_post.mean():.0f}")
put("ChatChange", sgn(cb.mean())); put("VdChange", sgn(vd.mean()))
put("ChatChangeAbs", f"{abs(cb.mean()):.0f}")
put("ChatDown", int((cb < 0).sum())); put("ChatSame", int((cb == 0).sum())); put("ChatUp", int((cb > 0).sum()))
put("VdDown", int((vd < 0).sum())); put("VdSame", int((vd == 0).sum())); put("VdUp", int((vd > 0).sum()))
w_cb, w_vd = wilcoxon_exact(cb), wilcoxon_exact(vd)
put("ChatVsZeroP", w_cb["p"], "p"); put("VdVsZeroP", w_vd["p"], "p")
h1 = wilcoxon_exact(dd)
ci = boot_ci(rb, dd.values)
put("PrimaryMedian", sgn(np.median(dd), 0 if float(np.median(dd)).is_integer() else 1)); put("PrimaryP", h1["p"], "p")
put("PrimaryWplus", g(h1["wp"])); put("PrimaryWminus", g(h1["wm"])); put("PrimaryNnz", h1["n"])
put("PrimaryR", f"{h1['r']:.2f}"); put("PrimaryRlo", f"{ci[0]:.2f}"); put("PrimaryRhi", f"{ci[1]:.2f}")
# robustness: drop the single pair that most contradicts H1 (most negative VistaDex - chatbot difference)
_i = int(np.argmin(dd)); _dd = np.delete(np.asarray(dd, float), _i); _h = wilcoxon_exact(_dd)
put("LooMedian", sgn(np.median(_dd), 0 if float(np.median(_dd)).is_integer() else 1)); put("LooP", _h["p"], "p"); put("LooN", len(_dd))
put("LooVd", sgn(float(cp.vistadex_delta.iloc[_i]))); put("LooChat", sgn(float(cp.chatbot_delta.iloc[_i])))
# the "before" sliders (study track, TEST excluded): how often they were left at the starting 50
_reg = {e["session_id"]: e["payload"].get("code") for e in ev if e["type"] == "participant_registered"}
_pre = [e["payload"] for e in ev if e["type"] == "confidence_pre" and _reg.get(e["session_id"])]
_vdp = [x for x in _pre if x["condition"] == "vistadex"]; _cbp = [x for x in _pre if x["condition"] == "baseline"]
put("VdPreN", len(_vdp)); put("VdPreUntouched", sum(1 for x in _vdp if x.get("moved") is False))
put("CbPreN", len(_cbp)); put("CbPreFifty", sum(1 for x in _cbp if x["value"] == 50))
put("PairsCbPreFifty", int((cp.chatbot_pre == 50).sum()))
_ver = cp.study_version.astype(str).str.extract(r"study-(\d+)")[0].astype(float)
put("OrderFixedPairs", int((_ver < 19).sum()))
# post hoc: when VistaDex came second and its "before" was untouched, carry the chatbot "after" forward as the
# VistaDex "before"; when VistaDex came first and was untouched, leave the pair out
_cf = []
for _, r in cp.iterrows():
    vpre = float(r.vistadex_pre)
    if str(r.vistadex_preMoved).lower() == "false":
        if r.order == "vistadex-first":
            continue
        vpre = float(r.chatbot_post)
    _cf.append((float(r.vistadex_post) - vpre) - float(r.chatbot_delta))
_hc = wilcoxon_exact(_cf)
put("CarryN", len(_cf)); put("CarryMedian", sgn(np.median(_cf), 0 if float(np.median(_cf)).is_integer() else 1)); put("CarryP", _hc["p"], "p")
assert abs(h1["p"] - summ["h1"]["paired"]["test"]["p"]) < 1e-6, (h1["p"], summ["h1"]["paired"]["test"]["p"])

# sensitivity (a): VistaDex 'before' slider moved off its start
moved = cp.vistadex_preMoved.astype(str) == "True"
put("NSliderDefault", int((~moved).sum())); put("NSliderMoved", int(moved.sum()))
sa = wilcoxon_exact(dd[moved]); put("SensMovedP", sa["p"], "p"); put("SensMovedMedian", sgn(np.median(dd[moved])))
put("SensMovedR", f"{sa['r']:.2f}")
ci_a = boot_ci(rb, dd[moved].values); put("SensMovedRlo", f"{ci_a[0]:.2f}"); put("SensMovedRhi", f"{ci_a[1]:.2f}")
# (b): confidence after
da = cp.vistadex_post.astype(float) - cp.chatbot_post.astype(float)
sb = wilcoxon_exact(da); ci_b = boot_ci(rb, da.values)
put("SensAfterP", sb["p"], "p"); put("SensAfterMedian", sgn(np.median(da))); put("SensAfterR", f"{sb['r']:.2f}")
put("SensAfterRlo", f"{ci_b[0]:.2f}"); put("SensAfterRhi", f"{ci_b[1]:.2f}")
# (c): linear mixed model confidence ~ tool * time + order + (1 | participant)
import statsmodels.formula.api as smf
long = []
for _, r in cp.iterrows():
    for tool, c in [("chatbot", "chatbot"), ("vistadex", "vistadex")]:
        for time, col in [(0, "pre"), (1, "post")]:
            long.append(dict(pid=r.code, tool=int(tool == "vistadex"), time=time, order=int(r.order == "vistadex-first"), conf=float(r[f"{c}_{col}"])))
L = pd.DataFrame(long)
mm = smf.mixedlm("conf ~ tool * time + order", L, groups=L.pid).fit(reml=True)
b, se, pv = mm.params["tool:time"], mm.bse["tool:time"], mm.pvalues["tool:time"]
lo, hi = mm.conf_int().loc["tool:time"]
put("LmmB", f"{b:.1f}"); put("LmmLo", f"{lo:.1f}"); put("LmmHi", f"{hi:.1f}"); put("LmmP", pv, "p"); put("LmmSE", f"{se:.1f}")
put("LmmTimeB", sgn(mm.params["time"], 1)); put("LmmTimeP", mm.pvalues["time"], "p")
put("LmmOrderB", sgn(mm.params["order"], 1)); put("LmmOrderP", mm.pvalues["order"], "p")
# order check (pre-specified) and first part only (exploratory)
ob = cp.order == "baseline-first"
mo = stats.mannwhitneyu(dd[ob], dd[~ob], alternative="two-sided")
put("OrderP", mo.pvalue, "p")
f_cb, f_vd = cb[ob], vd[~ob]
mf = stats.mannwhitneyu(f_cb, f_vd, alternative="two-sided")
put("FirstChat", sgn(f_cb.mean())); put("FirstVd", sgn(f_vd.mean())); put("FirstP", mf.pvalue, "p")
# carry-over
co = []
for _, r in cp.iterrows():
    fst, snd = ("chatbot", "vistadex") if r.order == "baseline-first" else ("vistadex", "chatbot")
    co.append(r[f"{snd}_pre"] - r[f"{fst}_post"])
co = np.array(co, float)
put("CarryExact", int((co == 0).sum())); put("CarryGap", sgn(co.mean()))

# ---------------- secondary family (Holm) ----------------
# time on each part, from condition_started -> condition_ended
evs = sorted(ev, key=lambda e: (e["session_id"], e["ts"]))
T = collections.defaultdict(dict)
by_s = collections.defaultdict(list)
for e in evs:
    by_s[e["session_id"]].append(e)
for s_, es in by_s.items():
    for c in ["baseline", "vistadex"]:
        a = [e["ts"] for e in es if e["type"] == "condition_started" and e["payload"].get("condition") == c]
        z = [e["ts"] for e in es if e["type"] == "condition_ended" and e["payload"].get("condition") == c]
        if a and z:
            T[s_][c] = (pd.Timestamp(z[-1]) - pd.Timestamp(a[0])).total_seconds() / 60
cp["time_chatbot"] = sid0.map(lambda s: T.get(s, {}).get("baseline"))
cp["time_vistadex"] = sid0.map(lambda s: T.get(s, {}).get("vistadex"))
for k in ["chatbot_sourcesChecked", "vistadex_sourcesChecked"]:
    cp[k + "_n"] = cp[k].astype(str).map({"0": 0, "1-2": 1, "3+": 2})
rows = [
    ("Confidence change (0--100)", "chatbot_delta", "vistadex_delta", "primary"),
    ("Confidence after (0--100)", "chatbot_post", "vistadex_post", "sec"),
    ("Trust in the assessment (1--7)", "chatbot_trust", "vistadex_trust", "sec"),
    ("Useful for judging (1--7)", "chatbot_usefulness", "vistadex_usefulness", "sec"),
    ("Helped see what to verify (1--7)", "chatbot_helpfulness", "vistadex_helpfulness", "sec"),
    ("Effort (1--7)", "chatbot_effort", "vistadex_effort", "sec"),
    ("Sources checked, self-report (0--2)", "chatbot_sourcesChecked_n", "vistadex_sourcesChecked_n", "sec"),
    ("Time on the part (min)", "time_chatbot", "time_vistadex", "sec"),
]
res = []
for lab, a, b_, kind in rows:
    x, y = cp[a].astype(float), cp[b_].astype(float)
    ok = x.notna() & y.notna()
    d = (y - x)[ok]
    w = wilcoxon_exact(d)
    ci_ = boot_ci(rb, d.values)
    res.append(dict(label=lab, a=a, kind=kind, n=int(ok.sum()), cb=iqr(x[ok]), vd=iqr(y[ok]), cbm=x[ok].mean(), vdm=y[ok].mean(),
                    p=w["p"], r=w["r"], lo=ci_[0], hi=ci_[1], wp=w["wp"], wm=w["wm"]))
sec = [r_ for r_ in res if r_["kind"] == "sec"]
adj = holm([r_["p"] for r_ in sec])
for r_, a_ in zip(sec, adj):
    r_["holm"] = a_
res[0]["holm"] = None
names = {"chatbot_post": "After", "chatbot_trust": "Trust", "chatbot_usefulness": "Useful", "chatbot_helpfulness": "Verify",
         "chatbot_effort": "Effort", "chatbot_sourcesChecked_n": "SelfSrc", "time_chatbot": "Time"}
for r_ in sec:
    nm = names[r_["a"]]
    put(f"Sec{nm}P", r_["p"], "p"); put(f"Sec{nm}Holm", r_["holm"], "p"); put(f"Sec{nm}R", f"{r_['r']:.2f}")
    put(f"Sec{nm}Chat", g(r_["cbm"]) if nm != "Time" else f"{r_['cb'][0]:.1f}")
    put(f"Sec{nm}Vd", g(r_["vdm"]) if nm != "Time" else f"{r_['vd'][0]:.1f}")
put("SecTrustChat", f"{res[2]['cbm']:.1f}"); put("SecTrustVd", f"{res[2]['vdm']:.1f}")
put("SecEffortChat", f"{res[5]['cbm']:.1f}"); put("SecEffortVd", f"{res[5]['vdm']:.1f}")
put("NSecFamily", len(sec))

with open(f"{OUT}/table1.tex", "w") as f:
    f.write("% generated by paper/scripts/stats.py -- do not edit\n")
    f.write("\\begin{tabular}{@{}lccccc@{}}\n\\toprule\n")
    f.write("Measure & Chatbot & \\vd & $p$ & Holm $p$ & $r$ [95\\% CI] \\\\\n\\midrule\n")
    for r_ in res:
        c1 = f"{g(r_['cb'][0])} [{g(r_['cb'][1])}, {g(r_['cb'][2])}]"
        c2 = f"{g(r_['vd'][0])} [{g(r_['vd'][1])}, {g(r_['vd'][2])}]"
        hp = "primary" if r_["holm"] is None else fmt_p(r_["holm"])
        f.write(f"{r_['label']} & {c1} & {c2} & {fmt_p(r_['p'])} & {hp} & {r_['r']:.2f} [{r_['lo']:.2f}, {r_['hi']:.2f}] \\\\\n".replace("[-", "[$-$").replace(" -0.", " $-$0."))
    f.write("\\bottomrule\n\\end{tabular}\n")

# ---------------- H2 evidence use ----------------
put("NRunsDoneDeep", len(runs))
put("RunsSrcExpanded", int((runs.sources_toggle > 0).sum())); put("PctSrcExpanded", f"{100 * (runs.sources_toggle > 0).mean():.0f}")
put("RunsSrcPage", int((runs.link_clicks > 0).sum())); put("RunsBreakdown", int((runs.breakdown > 0).sum()))
put("RunsAnyInspect", int(runs.any_inspect.sum())); put("PctAnyInspect", f"{100 * runs.any_inspect.mean():.0f}")
put("NSrcToggles", int(runs.sources_toggle.sum()))
put("RunsSrcOrLink", int(runs.sources_or_link.sum())); put("PctSrcOrLink", f"{100 * runs.sources_or_link.mean():.0f}")
selfrep = [e["payload"].get("verified_sources") for e in ev if e["type"] == "condition_ended" and e["payload"].get("condition") == "vistadex"]
put("SelfNoneVd", sum(1 for x in selfrep if x == 0)); put("SelfNVd", len(selfrep))
# NOTE: condition_ended.verified_sources is the number of source pages opened (telemetry), not a self-report.
put("RunsNoSrcPageVd", sum(1 for x in selfrep if x == 0)); put("RunsEndedVd", len(selfrep))
selfcb = [e["payload"].get("verified_sources") for e in ev if e["type"] == "condition_ended" and e["payload"].get("condition") == "baseline"]
put("SelfNoneChat", sum(1 for x in selfcb if x == 0)); put("SelfNChat", len(selfcb))
# per pair: opened evidence (sources expanded or a source page) in the matched run
ins = runs.set_index("run").sources_or_link
cp["inspected"] = cp.vistadex_runId.map(ins).fillna(False).astype(bool)
put("NInspected", int(cp.inspected.sum())); put("NNotInspected", int((~cp.inspected).sum()))
# self-report (survey) per complete pair, and how it lines up with what was opened
sr_vd = cp.vistadex_sourcesChecked.astype(str); sr_cb = cp.chatbot_sourcesChecked.astype(str)
put("SelfRepN", len(cp)); put("SelfRepNoneVd", int((sr_vd == "0").sum())); put("SelfRepNoneChat", int((sr_cb == "0").sum()))
put("InspSaidNone", int((cp.inspected & (sr_vd == "0")).sum()))
clk = cp.vistadex_runId.map(runs.set_index("run").link_clicks).fillna(0) > 0
put("ClickedPairs", int(clk.sum())); put("ClickedSaidThreePlus", int((clk & (sr_vd == "3+")).sum()))
put("NotInspSaidSome", int((~cp.inspected & (sr_vd != "0")).sum()))

# ---------------- H4 (association) ----------------
gi, gn = vd[cp.inspected], vd[~cp.inspected]
mw = stats.mannwhitneyu(gi, gn, alternative="two-sided")
dlt = cliffs(gi, gn); ci_d = boot_ci(cliffs, gi.values, gn.values, paired=False)
put("InspMean", sgn(gi.mean())); put("NotInspMean", sgn(gn.mean())); put("InspP", mw.pvalue, "p")
put("InspDelta", f"{dlt:.2f}".replace("-", "$-$")); put("InspDeltaLo", f"{ci_d[0]:.2f}".replace("-", "$-$")); put("InspDeltaHi", f"{ci_d[1]:.2f}".replace("-", "$-$"))
put("InspTrust", f"{cp.vistadex_trust[cp.inspected].mean():.1f}"); put("NotInspTrust", f"{cp.vistadex_trust[~cp.inspected].mean():.1f}")
mwc = stats.mannwhitneyu(cb[cp.inspected], cb[~cp.inspected], alternative="two-sided")
put("InspChatP", mwc.pvalue, "p"); put("InspChatMean", sgn(cb[cp.inspected].mean())); put("NotInspChatMean", sgn(cb[~cp.inspected].mean()))

# ---------------- H3 labels ----------------
h3 = summ["h3"]["byClaimStatus"]
put("NVotes", sum(v["votes"] for v in h3.values()))
put("NVoteRuns", votes[votes["item"] == "claim"].run_id.nunique())
for s_, nm in [("confirmed", "Confirmed"), ("disputed", "Disputed"), ("contradicted", "Contradicted"), ("unverified", "Unverified")]:
    put(f"Agree{nm}", h3[s_]["agreePct"]); put(f"Disagree{nm}", f"{100 * h3[s_]['disagree'] / h3[s_]['votes']:.0f}"); put(f"Votes{nm}", h3[s_]["votes"])
cv = votes[votes["item"] == "claim"].copy()
cv["agree"] = cv.vote == "agree"
per = cv.groupby(["run_id", "claim_status"]).agree.mean().unstack()
bb = per.dropna(subset=["confirmed", "unverified"])
dfr = bb.confirmed - bb.unverified
kpos, kneg = int((dfr > 0).sum()), int((dfr < 0).sum())
put("WithinRuns", len(bb)); put("WithinPos", kpos); put("WithinNeg", kneg); put("WithinTie", int((dfr == 0).sum()))
put("WithinSignP", binom2(kpos, kpos + kneg), "p")
allagree = cv.groupby("run_id").vote.apply(lambda x: (x == "agree").all())
put("RunsAllAgree", int(allagree.sum())); put("RunsVoted", len(allagree))
# permutation test on the status x vote table (chi-square statistic), 10,000 shuffles
tab = pd.crosstab(cv.claim_status, cv.vote)
chi_obs = stats.chi2_contingency(tab, correction=False)[0]
rng = np.random.default_rng(RNG_SEED)
stl = cv.claim_status.values.copy(); vt = cv.vote.values
ge = 0
for _ in range(BOOT):
    rng.shuffle(stl)
    ge += stats.chi2_contingency(pd.crosstab(stl, vt), correction=False)[0] >= chi_obs - 1e-9
put("VotePermP", (ge + 1) / (BOOT + 1), "p"); put("VoteChi", f"{chi_obs:.1f}")
comp_ = summ["comprehension"]
put("ComprehOK", comp_["honest_uncertainty"]); put("ComprehN", sum(comp_.values()))
put("ComprehPct", f"{100 * comp_['honest_uncertainty'] / sum(comp_.values()):.0f}")
ob_ = summ["h3"]["byObjectionSeverity"]
put("ObjAgree", f"{100 * sum(v['agree'] for v in ob_.values()) / sum(v['votes'] for v in ob_.values()):.0f}")
put("ObjAgreeHigh", ob_["high"]["agreePct"]); put("ObjAgreeLow", ob_["low"]["agreePct"])
put("NFlags", summ["flags"]["total"])

# ---------------- H5 preferences ----------------
pc = cpc.reindex(cp.code)
prefs = [("pref_honesty", "Honest about what it did not know", "Honesty"), ("pref_accuracy", "Clearer which claims are true or false", "Accuracy"),
         ("pref_overall", "Helped more overall", "Overall"), ("pref_decision", "Better for deciding", "Decision"),
         ("pref_risks", "Showed the risks better", "Risks"), ("pref_evidence", "Better evidence", "Evidence")]
P = []
for col, lab, nm in prefs:
    c = pc[col].value_counts()
    v_, b_, s_ = int(c.get("vistadex", 0)), int(c.get("chatbot", 0)), int(c.get("same", 0))
    P.append(dict(col=col, label=lab, nm=nm, vd=v_, cb=b_, same=s_, p=binom2(v_, v_ + b_)))
padj = holm([x["p"] for x in P])
for x, a_ in zip(P, padj):
    x["holm"] = a_
    put(f"Pref{x['nm']}Vd", x["vd"]); put(f"Pref{x['nm']}Chat", x["cb"]); put(f"Pref{x['nm']}Same", x["same"])
    put(f"Pref{x['nm']}P", x["p"], "p"); put(f"Pref{x['nm']}Holm", a_, "p")
put("NPrefs", int(pc.pref_honesty.notna().sum()))
put("HonestPct", f"{100 * P[0]['vd'] / int(pc.pref_honesty.notna().sum()):.0f}")
first_opt = []
for col, *_ in prefs:
    for _, r in pc.iterrows():
        if isinstance(r[col], str) and r[col] != "same" and isinstance(r.pref_options_order, str):
            first_opt.append(r[col] == r.pref_options_order.split("_")[0].replace("chatbot", "chatbot"))
put("PrefFirstShown", sum(first_opt)); put("PrefFirstShownN", len(first_opt)); put("PrefFirstShownP", binom2(sum(first_opt), len(first_opt)), "p")
pd.DataFrame(P).to_csv(f"{A}/fig_prefs.csv", index=False)

# ---------------- exploratory ----------------
cp["ai_trust"] = sid0.map(lambda s: prof.get(s, {}).get("ai_trust")).astype(float)
cp["ai_use"] = sid0.map(lambda s: prof.get(s, {}).get("ai_use")).astype(float)
sp = lambda a, b_: stats.spearmanr(a, b_).statistic
for nm, y in [("Chat", cb), ("Vd", vd)]:
    r_ = stats.spearmanr(cp.ai_trust, y)
    ci_s = boot_ci(sp, cp.ai_trust.values, y.values)
    put(f"TrustRho{nm}", f"{r_.statistic:.2f}".replace("-", "$-$")); put(f"TrustRho{nm}P", r_.pvalue, "p")
    put(f"TrustRho{nm}Lo", f"{ci_s[0]:.2f}".replace("-", "$-$")); put(f"TrustRho{nm}Hi", f"{ci_s[1]:.2f}".replace("-", "$-$"))
hi_t = cp.ai_trust >= 5
put("NHighTrust", int(hi_t.sum()))
put("HighTrustChat", sgn(cb[hi_t].mean())); put("LowTrustChat", sgn(cb[~hi_t].mean()))
put("HighTrustVd", sgn(vd[hi_t].mean())); put("LowTrustVd", sgn(vd[~hi_t].mean()))
r_ = stats.spearmanr(cp.ai_use, cb); put("UseRhoChat", f"{r_.statistic:.2f}".replace("-", "$-$")); put("UseRhoChatP", r_.pvalue, "p")
# contradicted claims in the report vs change
for nm, y in [("Chat", "cb"), ("Vd", "vd")]:
    r_ = stats.spearmanr(resp.contra, resp[y]); ci_s = boot_ci(sp, resp.contra.values, resp[y].values)
    put(f"ContraRho{nm}", f"{r_.statistic:.2f}".replace("-", "$-$")); put(f"ContraRho{nm}P", r_.pvalue, "p")
    put(f"ContraRho{nm}Lo", f"{ci_s[0]:.2f}".replace("-", "$-$")); put(f"ContraRho{nm}Hi", f"{ci_s[1]:.2f}".replace("-", "$-$"))
put("NContra", len(resp))
# chatbot answer features (from the comparisons table) vs chatbot change
j = cp.set_index("code").join(cpc, rsuffix="_c")
j["hedge_rate"] = 1000 * j.chatbot_hedges / j.chatbot_words
feat = []
for col, lab in [("chatbot_words", "Words"), ("chatbot_links", "Links"), ("chatbot_verdict_phrases", "Verdict"), ("hedge_rate", "Hedges")]:
    ok = j[col].notna()
    r_ = stats.spearmanr(j[col][ok], j.chatbot_delta[ok])
    feat.append((lab, int(ok.sum()), r_.statistic, r_.pvalue))
    put(f"Feat{lab}Rho", f"{r_.statistic:.2f}".replace("-", "$-$")); put(f"Feat{lab}P", r_.pvalue, "p")
put("NFeat", feat[0][1])
put("ChatWordsMedian", f"{j.chatbot_words.median():,.0f}".replace(",", "{,}"))
put("ChatVerdictAnswers", int((j.chatbot_verdict_phrases > 0).sum()))
put("ChatHedgeMedian", f"{j.hedge_rate.median():.1f}")
put("ChatLinksMedian", f"{j.chatbot_links.median():.0f}"); put("ReportSourcesMedian", f"{j.report_sources.median():.0f}")
# what the report found that the chatbot answer also named (exploratory; automated name matching, H5)
cv = cmpc[cmpc["both"] == True]
put("NCovPairs", len(cv))
for nm, a, b_ in [("Claims", "claims_chatbot_mentioned", "report_claims"), ("Comp", "competitors_chatbot_named", "report_competitors"), ("Grave", "graveyard_chatbot_named", "report_graveyard_leads")]:
    num, den = int(cv[a].fillna(0).sum()), int(cv[b_].fillna(0).sum())
    put(f"Cov{nm}", int(100 * num / den + 0.5)); put(f"Cov{nm}Num", num); put(f"Cov{nm}Den", den)
put("CovVerdictAnswers", int((cv.chatbot_verdict_phrases.fillna(0) > 0).sum()))
# quiz
q = summ["quiz"]
put("QuizStarted", q["started"]); put("QuizLive", q["liveRuns"]); put("QuizCorrect", q["correctPct"])

# robustness table for the appendix
with open(f"{OUT}/robustness.tex", "w") as f:
    f.write("% generated by paper/scripts/stats.py -- do not edit\n\\begin{tabular}{@{}lcccc@{}}\n\\toprule\n")
    f.write("Analysis of H1 & $n$ & Estimate & $p$ & Effect [95\\% CI] \\\\\n\\midrule\n")
    f.write(f"Primary: change, \\vd{{}} $-$ chatbot (Wilcoxon) & {len(cp)} & median {sgn(np.median(dd), 0 if float(np.median(dd)).is_integer() else 1)} & {fmt_p(h1['p'])} & $r$={h1['r']:.2f} [{ci[0]:.2f}, {ci[1]:.2f}] \\\\\n")
    f.write(f"(a) Only pairs that moved the \\vd{{}} `before' slider & {int(moved.sum())} & median {sgn(np.median(dd[moved]))} & {fmt_p(sa['p'])} & $r$={sa['r']:.2f} [{ci_a[0]:.2f}, {ci_a[1]:.2f}] \\\\\n".replace("[-", "[$-$"))
    f.write(f"(b) Confidence after instead of change & {len(cp)} & median {sgn(np.median(da))} & {fmt_p(sb['p'])} & $r$={sb['r']:.2f} [{ci_b[0]:.2f}, {ci_b[1]:.2f}] \\\\\n")
    f.write(f"(c) Mixed model, tool $\\times$ time (points) & {len(cp)} & $b$={b:.1f} & {fmt_p(pv)} & [{lo:.1f}, {hi:.1f}] \\\\\n")
    f.write(f"Order check: difference by order (Mann--Whitney) & {int(ob.sum())}+{int((~ob).sum())} & & {fmt_p(mo.pvalue)} & \\\\\n")
    f.write(f"First part only, between subjects (Mann--Whitney) & {int(ob.sum())}+{int((~ob).sum())} & {sgn(f_cb.mean())} vs {sgn(f_vd.mean())} & {fmt_p(mf.pvalue)} & $\\delta$={cliffs(f_vd, f_cb):.2f} \\\\\n".replace("=-", "=$-$"))
    f.write("\\bottomrule\n\\end{tabular}\n")
    f.write("% exploratory features of the chatbot answer vs chatbot change\n")

with open(f"{OUT}/features.tex", "w") as f:
    f.write("% generated by paper/scripts/stats.py -- do not edit\n\\begin{tabular}{@{}lccc@{}}\n\\toprule\n")
    f.write("Chatbot answer feature & $n$ & $\\rho$ with chatbot change & $p$ \\\\\n\\midrule\n")
    labs = {"Words": "Length (words)", "Links": "Links that survived the paste", "Verdict": "Verdict phrases", "Hedges": "Hedges per 1,000 words"}
    for lab, n_, rho, pv_ in feat:
        f.write(f"{labs[lab]} & {n_} & {rho:.2f} & {fmt_p(pv_)} \\\\\n".replace(" -0.", " $-$0."))
    f.write(f"Prior trust in AI chatbots & {len(cp)} & {stats.spearmanr(cp.ai_trust, cb).statistic:.2f} & {fmt_p(stats.spearmanr(cp.ai_trust, cb).pvalue)} \\\\\n".replace(" -0.", " $-$0."))
    f.write(f"Prior use of AI chatbots & {len(cp)} & {stats.spearmanr(cp.ai_use, cb).statistic:.2f} & {fmt_p(stats.spearmanr(cp.ai_use, cb).pvalue)} \\\\\n".replace(" -0.", " $-$0."))
    f.write(f"Contradicted claims in the \\vd{{}} report & {len(resp)} & {stats.spearmanr(resp.contra, resp.cb).statistic:.2f} & {fmt_p(stats.spearmanr(resp.contra, resp.cb).pvalue)} \\\\\n".replace(" -0.", " $-$0."))
    f.write("\\bottomrule\n\\end{tabular}\n")

# ---------------- figure data (outside the repo) ----------------
cp[["code", "order", "chatbot_pre", "chatbot_post", "vistadex_pre", "vistadex_post", "chatbot_delta", "vistadex_delta", "ai_trust", "inspected"]].to_csv(f"{A}/fig_pairs.csv", index=False)
tab.to_csv(f"{A}/fig_votes.csv")

# ---------------- write ----------------
with open(f"{OUT}/numbers.tex", "w") as f:
    f.write(f"% generated by paper/scripts/stats.py from the Research Console export of {snapshot} -- do not edit\n")
    for k in sorted(N):
        f.write(f"\\newcommand{{\\{k}}}{{{N[k]}\\xspace}}\n")
json.dump(J, open(f"{OUT}/numbers.json", "w"), indent=1, sort_keys=True, default=str)
print(f"{len(N)} numbers -> paper/generated/numbers.tex; table1.tex, robustness.tex, features.tex")
for k in ["NPairs", "NEnrolled", "PrimaryMedian", "PrimaryP", "PrimaryR", "PrimaryRlo", "PrimaryRhi", "SensMovedP", "SensAfterP", "LmmB", "LmmLo", "LmmHi", "LmmP",
          "WithinSignP", "VotePermP", "InspP", "InspDelta", "InspDeltaLo", "InspDeltaHi", "TrustRhoChat", "TrustRhoChatLo", "TrustRhoChatHi", "TrustRhoVd", "PrefHonestyHolm", "PrefAccuracyHolm",
          "SecTrustP", "SecTrustHolm", "SecTimeP", "SecTimeHolm", "PrefFirstShown", "PrefFirstShownN", "OrderP", "ContraRhoChat"]:
    print(f"  {k} = {N[k]}")
