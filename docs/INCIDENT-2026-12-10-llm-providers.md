# Incident, 10 Dec 2026: reports without evidence (AI model providers down)

Branch `fix/llm-fallbacks`. For Lakshit, who is adding a Claude (Anthropic) API key. Everything below was found
from the live Worker's traces (Research Console, `/export?table=traces`) and a live screening on 10 Dec.

## What users saw

Reports with every claim "Unverified", "0 independent sources", no similar products and no Big Tech section,
and "Not enough data" for the score. Example (screenshot, 10 Dec 01:03 IST): 4 claims, 0 sources, 3 leads, 5 objections.

## Root cause: the AI models that read the search results, not the search

Search (TinyFish) works: in every run on 10 Dec each query returned 5 results and 4 to 5 pages were fetched.
What fails is the model that reads those pages:

| Provider | Error in the traces | Since |
|---|---|---|
| Mistral (primary for claims, competitors, Big Tech, objections) | `HTTP 402 "Please resolve your last payment failure to restore access."` on **every** call | between 1 Dec (last good run) and 10 Dec |
| Groq (fallback, free tier) | `HTTP 429 Rate limit reached for model openai/gpt-oss-120b` after a few calls per report | 10 Dec, once all traffic fell back to it |

With Mistral down, every call fell back to Groq, which ran out mid-report:
- claim judging ended as `abstain(all-providers-failed)` → shown as "Unverified";
- competitors and Big Tech were skipped as `reader unavailable`;
- where Groq did answer, it marked almost every page irrelevant (00:49 run: 0 of 12 judgements kept; the last
  Mistral run on 1 Dec kept 21 of 30).

Last good run: 1 Dec 22:06 IST (Mistral, 21 judgements kept, competitors and Big Tech found).

## What this branch changes (tested, not yet deployed)

1. **Claude as a backend** (`prototype/core/providers/anthropic.js`): Anthropic Messages API, tried first when
   `ANTHROPIC_API_KEY` is set. Default `claude-opus-5-5` (low effort, for speed), fallback `claude-sonnet-5-5`;
   both changeable with `ANTHROPIC_MODEL` / `ANTHROPIC_FALLBACK_MODELS`. Plain `fetch` through `http.js` (the
   repo has no runtime dependencies, and every call must count against Cloudflare's 50-call budget and the
   150 s run deadline). The system prompt goes top-level; no temperature (newer API versions reject it);
   a refusal, a cut-off reply or any error status moves on to the next model.
2. **More fallback models** (`llm.js` `routesFromEnv`): order Claude → Mistral → Groq, each with fallbacks
   (`MISTRAL_FALLBACK_MODELS`, `GROQ_FALLBACK_MODELS`, comma-separated, "" turns them off). See docs/DEPLOY.md §2.
3. **A failing model is skipped for the rest of the run** (`createLLM`): 401/402/403 or a billing message marks
   the whole provider down; anything else marks that model down. Each call tries at most 3 fresh models.
   Without this, the extra fallbacks would spend the run's call budget before the Objector runs (the Worker
   test caught it: 45 calls used, Objector starved).
4. `PIPELINE_VERSION` 2026-12-10a: reports cached during the outage (24 h cache) are not served again.
5. Tests: `tests/llm-fallbacks.test.js` (9); `tests/providers.test.js` now checks provider order rather than
   one model per provider. `npm test` 257 pass.

## To do (Lakshit)

1. **Add the key** (it is never written in a file):
   ```bash
   cd worker && npx wrangler secret put ANTHROPIC_API_KEY
   ```
2. Merge this branch (merge commit); the deploy workflow ships the Worker and the site.
3. **Verify live**: run one screening, then in the Research Console check the newest trace has
   `llm_call` with `provider: "anthropic"` for extract, classify and objector, claims with sources, and a
   competitors section. A quick check without the console:
   ```bash
   curl -s -m 250 -X POST https://vistadex-proxy.vistadex-team.workers.dev/screen -H "Origin: https://vistadex-app.pages.dev" -H "Content-Type: application/json" -H "X-VistaDex-Record: no" -d '{"title":"Flatmate rent and bill splitter","pitch":"Split rent and utility bills with flatmates automatically, for renters in India.","problem":"No app handles shared rent and bills for flatmates in India. India'"'"'s residential rental market is worth $20B.","solution":"We are building an app that splits rent, electricity and internet bills between flatmates and collects each share automatically over UPI, at ₹99/month.","moat":"Our moat is partnerships with 30 housing societies in Bengaluru.","markets":["India"]}' | node -e 'let s="";process.stdin.on("data",d=>s+=d).on("end",()=>{const r=JSON.parse(s);for(const c of r.claims)console.log(c.status,c.source_urls.length,c.claim);console.log("competitors" in r.search ? "competitors searched" : "NO competitors")})'
   ```
4. **Check the fallback model ids** on the team's accounts after the first run: unverified ids
   (`open-mistral-nemo`, `llama-3.1-8b-instant`, `qwen/qwen3-32b`) fail once with 404 and are skipped; drop or
   replace them via the `*_FALLBACK_MODELS` vars if the trace shows that.
5. **Cost**: Opus is the strongest default; a report makes about 10 to 15 model calls. If cost matters more,
   set `ANTHROPIC_MODEL=claude-haiku-5-5` (cheaper and faster; judge quality on a few reports first).

## Still open (not fixed in this branch)

1. **The Mistral bill.** Whoever owns the Mistral account must resolve the failed payment; until then Mistral is
   skipped after one 402 per run. Groq's free tier alone can't carry a report.
2. **The report hides a reader failure.** When the model fails, the summary says "We checked 4 claims but found no
   independent sources", which reads as "nothing exists". It should say the reading service was unavailable
   (trace router `abstain(all-providers-failed)`, `reader unavailable`). That's a visitor-facing change: it
   needs a STUDY_VERSION bump.
3. **Groq judges harshly.** When it answered, it marked nearly every page irrelevant; prompts were tuned on Mistral.
   Compare Claude's judgements with the 1 Dec Mistral run before trusting a new default.
4. **Study data from the outage.** Participants who ran a VistaDex report between Mistral's payment failure
   (after 1 Dec 22:06 IST) and the fix saw degraded reports. Flag those pairs in the analysis (Research Console:
   their report snapshot shows 0 sources on every claim and no competitors).
5. **Trace detail for unrecorded runs.** Runs sent with `X-VistaDex-Record: no` keep a minimal trace without
   search results, which makes a live diagnosis look like "searches empty". Keep that in mind when debugging.
