#!/usr/bin/env python3
"""Deep analysis over every telemetry event, beyond the console's report.

    python3 paper/scripts/deep_analysis.py <dir>

<dir> (outside the repo) holds data/events.json and data/comparisons.json (Research Console exports:
/export?table=events and /export?table=comparisons&full=1) and analysis/ (the --out folder of
analysis/study_analysis.mjs). Prints every finding with its n; writes analysis/deep_runs.csv,
analysis/deep_responsiveness.csv and analysis/profile_trust.csv for the figures. TEST codes are left out.
Exploratory: none of these tests was in the pre-specified plan except where the paper says so.
"""
import json, sys, collections
import numpy as np, pandas as pd
from scipy import stats
S = sys.argv[1]
ev = json.load(open(f"{S}/data/events.json")); comp = json.load(open(f"{S}/data/comparisons.json"))
A = f"{S}/analysis"; p = pd.read_csv(f"{A}/paired.csv"); cp = p[p.complete == True].copy()
for k in ["chatbot_sourcesChecked", "vistadex_sourcesChecked"]: cp[k] = cp[k].astype(str).map({"0": 0, "1-2": 1, "3+": 2})
TEST = set()
for e in ev:
    if e["type"] == "participant_registered" and str(e["payload"].get("code", "")).upper().startswith("TEST"): TEST.add(e["session_id"])
ev = [e for e in ev if e["session_id"] not in TEST]
ev.sort(key=lambda e: (e["session_id"], e["ts"], e["seq"]))
H = lambda t: print("\n##", t)
# ---------- attribute every event to the latest run in its session ----------
cur = {}; runs = collections.defaultdict(lambda: collections.defaultdict(list)); runmeta = {}
for e in ev:
    s, t, pl = e["session_id"], e["type"], e["payload"] or {}
    if t == "run_started": cur[s] = pl["run_id"]; runmeta[pl["run_id"]] = dict(session=s, mode=pl.get("mode"), sample=pl.get("sample"), role=pl.get("role"), start=e["ts"], chars=pl.get("idea_chars"))
    rid = pl.get("run_id") or cur.get(s)
    if rid: runs[rid][t].append((e["ts"], pl))
done = {r for r in runs if runs[r]["run_completed"] and r.startswith("r_")}
study_sessions = {e["session_id"] for e in ev if e["type"] == "participant_registered" and e["payload"].get("track") == "study"}
H("Runs"); print("vistadex runs started", sum(1 for r in runmeta if r.startswith("r_")), "completed", len(done), "failed", sum(bool(runs[r]["run_failed"]) for r in runmeta), "cancelled", sum(bool(runs[r]["run_cancelled"]) for r in runmeta))
modes = collections.Counter(runmeta[r]["mode"] for r in done); print("modes of completed", modes)
durs = [runs[r]["run_completed"][0][1]["duration_ms"] / 1000 for r in done if runmeta[r]["mode"] == "live"]
print("live run duration s: median %.0f, IQR %.0f-%.0f, max %.0f, n %d" % (np.median(durs), *np.percentile(durs, [25, 75]), max(durs), len(durs)))
st = collections.Counter(); ncl = []
for r in done:
    c = runs[r]["run_completed"][0][1]["counts"]; ncl.append(c.get("claims", 0)); st.update(c.get("statuses", {}))
print("claims per run median", np.median(ncl), "status totals across completed runs", dict(st))
print("failures:", [ (pl["code"], pl["error"][:60]) for r in runmeta for _, pl in runs[r]["run_failed"]])
# ---------- evidence inspection per completed run ----------
H("Evidence inspection per completed VistaDex run")
rows = []
for r in done:
    c = collections.Counter(pl.get("control") for _, pl in runs[r]["control_pressed"])
    srcs = [pl for _, pl in runs[r]["control_pressed"] if pl.get("control") == "sources_toggle"]
    rows.append(dict(run=r, session=runmeta[r]["session"], study=runmeta[r]["session"] in study_sessions, sources_toggle=c["sources_toggle"], breakdown=c["score_breakdown_toggle"], jumps=c["report_section_jump"],
                     link_clicks=len(runs[r]["source_clicked"]), claim_expanded=sum(1 for _, pl in runs[r]["claim_expanded"] if pl.get("expanded")), nflags=len(runs[r]["report_flag"]),
                     graveyard_s=(runs[r]["graveyard_viewed"][0][1]["ms_after_report"] / 1000 if runs[r]["graveyard_viewed"] else None),
                     objections_s=(runs[r]["objections_viewed"][0][1]["ms_after_report"] / 1000 if runs[r]["objections_viewed"] else None),
                     dwell_s=sum(pl["ms"] for _, pl in runs[r]["claim_dwell"]) / 1000, report_s=sum(pl["visible_ms"] for _, pl in runs[r]["report_time"]) / 1000,
                     voted=len(runs[r]["claim_vote"]) + len(runs[r]["objection_vote"])))
R = pd.DataFrame(rows); R["any_inspect"] = (R.sources_toggle + R.breakdown + R.link_clicks + R.claim_expanded) > 0; R["sources_or_link"] = (R.sources_toggle + R.link_clicks) > 0
print("completed runs", len(R), "| expanded sources in-app:", (R.sources_toggle > 0).sum(), "| clicked out to a source:", (R.link_clicks > 0).sum(), "| either:", R.sources_or_link.sum(),
      "| opened score breakdown:", (R.breakdown > 0).sum(), "| any inspection (sources, breakdown, link, claim expand):", R.any_inspect.sum())
print("among voted runs (finished 'Your read'):", len(R[R.voted > 0]), "sources/link", R[R.voted > 0].sources_or_link.sum(), "breakdown", (R[R.voted > 0].breakdown > 0).sum())
print("study-track runs", R.study.sum(), "sources/link", R[R.study].sources_or_link.sum())
print("graveyard reached (s after report) median", R.graveyard_s.median(), "n", R.graveyard_s.notna().sum(), "| objections median", R.objections_s.median(), "n", R.objections_s.notna().sum())
print("report flags ('This looks wrong'):", R.nflags.sum(), "in", (R.nflags > 0).sum(), "runs")
R.to_csv(f"{A}/deep_runs.csv", index=False)
# map vistadex run -> pair
pr = cp.set_index("vistadex_runId")
R2 = R[R.run.isin(pr.index)].copy(); R2 = R2.join(pr[["code", "chatbot_delta", "vistadex_delta", "vistadex_trust", "chatbot_trust", "vistadex_preMoved"]], on="run")
H("Inspection vs outcomes (complete pairs)")
print("pairs with a matched completed run", len(R2), "| inspected sources or link:", R2.sources_or_link.sum())
for lab, g in R2.groupby("sources_or_link"): print(" inspected" if lab else " not inspected", "n", len(g), "VistaDex delta mean", round(g.vistadex_delta.mean(), 1), "abs", round(g.vistadex_delta.abs().mean(), 1), "trust", round(g.vistadex_trust.mean(), 2))
# ---------- confidence: levels, magnitude, direction, carry-over ----------
H("Confidence levels and movement (complete pairs)")
for c in ["chatbot", "vistadex"]:
    d = cp[f"{c}_delta"]; print(c, "pre %.1f post %.1f | mean change %.1f | mean |change| %.1f | down/same/up %d/%d/%d | SD %.1f" % (cp[f"{c}_pre"].mean(), cp[f"{c}_post"].mean(), d.mean(), d.abs().mean(), (d < 0).sum(), (d == 0).sum(), (d > 0).sum(), d.std()))
w = stats.wilcoxon(cp.chatbot_delta.abs(), cp.vistadex_delta.abs()); print("|change| chatbot vs vistadex Wilcoxon p", round(w.pvalue, 3))
lev = stats.levene(cp.chatbot_delta, cp.vistadex_delta); print("spread (Levene) p", round(lev.pvalue, 3))
# carry-over: second part's pre vs first part's post
co = []
for _, r in cp.iterrows():
    first, second = ("chatbot", "vistadex") if r.order == "baseline-first" else ("vistadex", "chatbot")
    co.append(dict(order=r.order, first_post=r[f"{first}_post"], second_pre=r[f"{second}_pre"], start=r[f"{first}_pre"], end=r[f"{second}_post"], second_pre_default=(r[f"{second}_pre"] == 50)))
CO = pd.DataFrame(co); CO["gap"] = CO.second_pre - CO.first_post; CO["total"] = CO.end - CO.start
print("second-part 'before' minus first-part 'after': mean %.1f, |gap| mean %.1f, exact carry-over %d/18, second pre at 50: %d" % (CO.gap.mean(), CO.gap.abs().mean(), (CO.gap == 0).sum(), CO.second_pre_default.sum()))
for o, g in CO.groupby("order"): print(" ", o, "start %.1f -> end %.1f (total %.1f, n %d)" % (g.start.mean(), g.end.mean(), g.total.mean(), len(g)))
print("total change start->end by order Mann-Whitney p", round(stats.mannwhitneyu(CO[CO.order == "baseline-first"].total, CO[CO.order == "vistadex-first"].total).pvalue, 3))
# first-part only (between-subjects, no carry-over)
f_cb = cp[cp.order == "baseline-first"].chatbot_delta; f_vd = cp[cp.order == "vistadex-first"].vistadex_delta
print("FIRST part only (between subjects): chatbot-first change mean %.1f (n %d), vistadex-first change mean %.1f (n %d), MW p %.3f" % (f_cb.mean(), len(f_cb), f_vd.mean(), len(f_vd), stats.mannwhitneyu(f_cb, f_vd).pvalue))
print("  vistadex-first 'before' moved:", cp[cp.order == "vistadex-first"].vistadex_preMoved.value_counts().to_dict())
# ---------- responsiveness: does change follow the evidence? ----------
H("Does confidence change follow the report's evidence? (Spearman)")
cm = {c["code"]: c for c in comp}
rr = []
for _, r in cp.iterrows():
    c = cm.get(r.code)
    if not c or not c.get("report_full"): continue
    rep = c["report_full"] if isinstance(c["report_full"], dict) else json.loads(c["report_full"])
    claims = rep.get("claims") or []
    sts = collections.Counter((cl.get("status") or cl.get("verdict") or "").lower() for cl in claims)
    n = max(1, len(claims))
    rr.append(dict(code=r.code, vd=r.vistadex_delta, cb=r.chatbot_delta, moved=str(r.vistadex_preMoved) != "False", score=c.get("report_score"), n=len(claims), contra=sts.get("contradicted", 0), conf=sts.get("confirmed", 0), unv=sts.get("unverified", 0), disp=sts.get("disputed", 0),
                   net=(sts.get("confirmed", 0) - sts.get("contradicted", 0)) / n, objections=len(rep.get("objections") or []), chat_chars=c.get("chatbot_chars"), web=c.get("chatbot_web_search"), tool=c.get("chatbot_tool")))
RR = pd.DataFrame(rr); print("pairs with full report", len(RR), "| report keys sample", list((cm[RR.code.iloc[0]]["report_full"] if isinstance(cm[RR.code.iloc[0]]["report_full"], dict) else json.loads(cm[RR.code.iloc[0]]["report_full"])).keys())[:14] if len(RR) else "")
for k in ["score", "net", "contra", "conf", "unv"]:
    if RR[k].notna().sum() > 4:
        a = stats.spearmanr(RR[k], RR.vd, nan_policy="omit"); b = stats.spearmanr(RR[k], RR.cb, nan_policy="omit")
        print(f"  {k:6s} vs VistaDex change rho {a.statistic:+.2f} p {a.pvalue:.3f} | vs chatbot change rho {b.statistic:+.2f} p {b.pvalue:.3f}")
m = RR[RR.moved]
if len(m) > 4:
    for k in ["score", "net"]:
        a = stats.spearmanr(m[k], m.vd); print(f"  moved-slider only (n {len(m)}): {k} vs VistaDex change rho {a.statistic:+.2f} p {a.pvalue:.3f}")
RR.to_csv(f"{A}/deep_responsiveness.csv", index=False)
# chatbot answer features vs chatbot change
cc = pd.read_csv(f"{A}/comparison.csv").set_index("code"); j = cp.set_index("code").join(cc, rsuffix="_c")
for k in ["chatbot_verdict_phrases", "chatbot_hedges", "chatbot_words", "chatbot_links"]:
    a = stats.spearmanr(j[k], j.chatbot_delta, nan_policy="omit"); print(f"  {k} vs chatbot change rho {a.statistic:+.2f} p {a.pvalue:.3f} (n {j[k].notna().sum()})")
print("  chatbot change by web search:", j.groupby("web_search").chatbot_delta.agg(["mean", "count"]).round(1).to_dict())
print("  chatbot change by tool:", j.groupby("tool").chatbot_delta.agg(["mean", "count"]).round(1).to_dict())
# ---------- votes: per-participant discrimination ----------
H("Claim votes: per-participant discrimination")
V = []
for r in done:
    last = {}
    for _, pl in runs[r]["claim_vote"]: last[pl["claim_index"]] = pl
    for pl in last.values(): V.append(dict(run=r, session=runmeta[r]["session"], status=pl["status"], vote=pl["vote"]))
V = pd.DataFrame(V); print("latest claim votes", len(V), "runs", V.run.nunique())
per = V.assign(agree=V.vote == "agree").groupby(["run", "status"]).agree.mean().unstack()
both = per.dropna(subset=["confirmed"]); print("runs with a confirmed claim voted", len(both))
for s in ["contradicted", "unverified", "disputed"]:
    b = per.dropna(subset=["confirmed", s])
    if len(b) >= 3:
        d = b.confirmed - b[s]; print(f"  within-run agree(confirmed) - agree({s}): mean {d.mean():+.2f}, n runs {len(b)}, positive {(d > 0).sum()}, zero {(d == 0).sum()}, negative {(d < 0).sum()}", "Wilcoxon p %.3f" % stats.wilcoxon(d[d != 0]).pvalue if (d != 0).sum() > 1 else "")
allsame = V.groupby("run").vote.nunique(); print("runs where every claim vote was the same answer:", (allsame == 1).sum(), "of", len(allsame), "| all 'agree':", V.groupby("run").vote.apply(lambda x: (x == "agree").all()).sum())
# votes after inspecting
V2 = V.merge(R[["run", "sources_or_link"]], on="run")
for lab, g in V2.groupby("sources_or_link"):
    t = g.assign(agree=g.vote == "agree").groupby("status").agree.agg(["mean", "count"]); print(" inspected" if lab else " not inspected", {k: (round(v["mean"], 2), int(v["count"])) for k, v in t.iterrows()})
# claim dwell by status
D = []
for r in done:
    stl = {}
    for _, pl in runs[r]["claim_vote"]: stl[pl["claim_index"]] = pl["status"]
    for _, pl in runs[r]["claim_dwell"]: D.append(dict(status=stl.get(pl["claim_index"]), s=pl["ms"] / 1000))
D = pd.DataFrame(D); print("claim dwell (s) by status:", D.groupby("status").s.agg(["median", "count"]).round(1).to_dict() if len(D) else "none")
# objections
H("Objections and flags")
O = []
for r in done:
    last = {}
    for _, pl in runs[r]["objection_vote"]: last[pl["objection_index"]] = pl
    O += [dict(sev=pl["severity"], vote=pl["vote"]) for pl in last.values()]
O = pd.DataFrame(O); print(pd.crosstab(O.sev, O.vote))
fl = [pl for r in done for _, pl in runs[r]["report_flag"]]; print("flags", collections.Counter((f["kind"], f.get("status") or f.get("severity")) for f in fl))
# ---------- comprehension x trust; profile covariates ----------
H("Comprehension, profile and trust")
comp_ans = {runmeta[r]["session"]: pl["answer"] for r in done for _, pl in runs[r]["comprehension_check"]}
prof = {}
for e in ev:
    if e["type"] == "participant_profile": prof[e["session_id"]] = e["payload"]
cp["session0"] = cp.sessions.astype(str).str.split(";").str[0]
cp["ai_trust"] = cp.session0.map(lambda s: prof.get(s, {}).get("ai_trust")); cp["ai_use"] = cp.session0.map(lambda s: prof.get(s, {}).get("ai_use")); cp["fam"] = cp.session0.map(lambda s: prof.get(s, {}).get("market_familiarity"))
cp["dtrust"] = cp.vistadex_trust - cp.chatbot_trust; cp["dd"] = cp.vistadex_delta - cp.chatbot_delta
for k in ["ai_trust", "ai_use", "fam"]:
    if cp[k].notna().sum() > 5:
        a = stats.spearmanr(cp[k], cp.dd, nan_policy="omit"); b = stats.spearmanr(cp[k], cp.dtrust, nan_policy="omit"); c2 = stats.spearmanr(cp[k], cp.chatbot_delta, nan_policy="omit")
        print(f"  {k} (median {cp[k].median()}): vs Δconfidence-change rho {a.statistic:+.2f} p {a.pvalue:.2f} | vs Δtrust rho {b.statistic:+.2f} p {b.pvalue:.2f} | vs chatbot change rho {c2.statistic:+.2f} p {c2.pvalue:.2f}")
print("  by role: ", cp.groupby(cp.session0.map(lambda s: next((e['payload'].get('role') for e in ev if e['session_id'] == s and e['type'] == 'participant_registered'), None))).agg(n=("code", "count"), cb=("chatbot_delta", "mean"), vd=("vistadex_delta", "mean"), dtrust=("dtrust", "mean")).round(1).to_dict("index"))
print("  own vs fixed idea:", cp.groupby(cp.idea == "own").agg(n=("code", "count"), cb=("chatbot_delta", "mean"), vd=("vistadex_delta", "mean"), cbpost=("chatbot_post", "mean"), vdpost=("vistadex_post", "mean")).round(1).to_dict("index"))
# ---------- time on task (behavioural effort) ----------
H("Time on each part (condition_started -> condition_ended), complete pairs")
T = collections.defaultdict(dict)
for s in set(e["session_id"] for e in ev):
    es = [e for e in ev if e["session_id"] == s]
    for c in ["baseline", "vistadex"]:
        st_ = [e["ts"] for e in es if e["type"] == "condition_started" and e["payload"].get("condition") == c]
        en_ = [e["ts"] for e in es if e["type"] == "condition_ended" and e["payload"].get("condition") == c]
        if st_ and en_: T[s][c] = (pd.Timestamp(en_[-1]) - pd.Timestamp(st_[0])).total_seconds() / 60
tt = pd.DataFrame([dict(s=s, **v) for s, v in T.items() if len(v) == 2]); tt = tt[(tt.baseline < 90) & (tt.vistadex < 90)]
print("sessions with both", len(tt), "| chatbot part median %.1f min, VistaDex part median %.1f min, Wilcoxon p %.3f" % (tt.baseline.median(), tt.vistadex.median(), stats.wilcoxon(tt.baseline, tt.vistadex).pvalue))
# ---------- funnel / screens / walkthrough / quiz / feedback ----------
H("Screens, welcome, walkthrough, feedback")
print("welcome choices", collections.Counter(e["payload"]["choice"] for e in ev if e["type"] == "welcome_choice"))
scr = collections.defaultdict(list)
for e in ev:
    if e["type"] == "screen_time": scr[e["payload"]["screen"]].append(e["payload"]["visible_ms"] / 1000)
print({k: (len(v), round(float(np.median(v)), 1)) for k, v in scr.items()})
wt = collections.defaultdict(list)
for e in ev:
    if e["type"] == "walkthrough_step_time": wt[e["payload"]["step"]].append(e["payload"]["visible_ms"] / 1000)
print("walkthrough started", sum(e["type"] == "walkthrough_started" for e in ev), "ended", collections.Counter(e["payload"]["how"] for e in ev if e["type"] == "walkthrough_ended"), {k: round(float(np.median(v)), 1) for k, v in wt.items()})
print("feedback", [ {k: v for k, v in e["payload"].items() if k != "email"} for e in ev if e["type"] == "feedback_submitted"])
print("registrations by track/source", collections.Counter((e["payload"].get("track"), e["payload"].get("source")) for e in ev if e["type"] == "participant_registered"))
print("chatbot answers: tools", collections.Counter(e["payload"].get("tool") for e in ev if e["type"] == "chatbot_answer"), "chars median", np.median([e["payload"].get("chars", 0) for e in ev if e["type"] == "chatbot_answer"]))
print("basis per condition", {c: collections.Counter(b for e in ev if e["type"] == "condition_survey" and e["payload"].get("condition") == c for b in (e["payload"].get("basis") or [])) for c in ["baseline", "vistadex"]})
print("verified_sources reported at condition end", {c: collections.Counter(e["payload"].get("verified_sources") for e in ev if e["type"] == "condition_ended" and e["payload"].get("condition") == c) for c in ["baseline", "vistadex"]})
with open(f"{A}/profile_trust.csv", "w") as f:
    for s_, pl in prof.items(): f.write(f"{s_},{pl.get('ai_trust')}\n")
