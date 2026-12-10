// ── llm.js — One LLM interface, several backends, ordered fallback ──
// Backends: Claude (Anthropic Messages API, anthropic.js) and OpenAI-compatible chat endpoints (Mistral, Groq).
// Keys are only ever passed in on the server side (Worker); the browser builds an empty chain.
// Every call goes through http.js: a timeout, one retry on 429 / 5xx, and the run's call budget.
import { resilientFetch } from "./http.js";
import { anthropicBackend, DEFAULT_CLAUDE_MODEL } from "./anthropic.js";

export class ProviderError extends Error {
  constructor(provider, status, message) {
    super(`${provider}: ${message}`);
    this.provider = provider;
    this.status = status;
  }
}

export class NoProviderAvailable extends Error {
  constructor(stage, attempts) {
    super(`no LLM provider available for stage "${stage}"`);
    this.stage = stage;
    this.attempts = attempts;
  }
}

function openAICompatible({ name, url, apiKey, model, fetchImpl, budget, sleep }) {
  const call = resilientFetch(fetchImpl, { budget, sleep });
  return {
    name,
    model,
    async complete({ messages, json = false, temperature = 0, maxTokens = 1500 }) {
      const body = { model, messages, temperature, max_tokens: maxTokens };
      if (json) body.response_format = { type: "json_object" };
      let res;
      try {
        res = await call(url, {
          method: "POST",
          headers: { "Content-Type": "application/json", Authorization: `Bearer ${apiKey}` },
          body: JSON.stringify(body),
        });
      } catch (err) {
        throw new ProviderError(name, 0, `network error: ${err.message}`);
      }
      if (!res.ok) {
        // Upstream error bodies go into traces: never let the key ride along.
        const detail = (await res.text().catch(() => "")).split(apiKey).join("[redacted]");
        throw new ProviderError(name, res.status, `HTTP ${res.status} ${detail.slice(0, 200)}`);
      }
      const data = await res.json();
      const content = data?.choices?.[0]?.message?.content;
      if (typeof content !== "string") throw new ProviderError(name, res.status, "empty completion");
      return content;
    },
  };
}

// Default model: openai/gpt-oss-120b — verified available on the team's Groq key
// (llama-3.3-70b-versatile is NOT on that account; override with GROQ_MODEL var).
export function groqBackend({ apiKey, model = "openai/gpt-oss-120b", fetchImpl, budget, sleep } = {}) {
  return openAICompatible({ name: "groq", url: "https://api.groq.com/openai/v1/chat/completions", apiKey, model, fetchImpl, budget, sleep });
}

export function mistralBackend({ apiKey, model = "mistral-small-latest", fetchImpl, budget, sleep } = {}) {
  return openAICompatible({ name: "mistral", url: "https://api.mistral.ai/v1/chat/completions", apiKey, model, fetchImpl, budget, sleep });
}

// routes: { default: [backend...], extract: [...], classify: [...], objector: [...] }
// A stage with no route of its own uses `default`. An empty chain means "no LLM":
// stages then take their deterministic path.
// A backend that fails once is skipped for the rest of the run (10 Dec 2026: Mistral 402 on every call, Groq 429).
// With several fallback models per provider, retrying a failing one for every claim would spend the run's call
// budget (45 of Cloudflare's 50) before the later stages run; one try per model per run bounds that.
//   whole provider (every model on that account): 401, 402, 403, or a billing / credit message
//   that model only: anything else (404 unknown model, 429 rate limit, 5xx, timeout, refusal)
export const MAX_TRIES = 3;
const ACCOUNT_DOWN = /credit balance|billing|payment|quota|insufficient/i;
function downKey(backend, err) {
  const st = err?.status;
  if (st === 401 || st === 402 || st === 403 || ACCOUNT_DOWN.test(err?.message || "")) return `provider:${backend.name}`;
  return `model:${backend.name}:${backend.model}`;
}

export function createLLM(routes = {}, trace = null) {
  const chainFor = stage => routes[stage] || routes.default || [];
  const down = new Set(); // one LLM per run (pipeline.js), so this lasts exactly one run
  const isDown = b => down.has(`provider:${b.name}`) || down.has(`model:${b.name}:${b.model}`);
  return {
    available(stage) {
      return chainFor(stage).length > 0;
    },
    async complete(stage, request) {
      const attempts = [];
      let tried = 0;
      for (const backend of chainFor(stage)) {
        if (isDown(backend)) { attempts.push({ provider: backend.name, model: backend.model, skipped: true }); continue; }
        // Stages run in parallel, so several calls can hit a failing model before it is marked down: each call
        // tries at most MAX_TRIES fresh models. Later calls skip those that failed and go on down the list.
        if (tried++ >= MAX_TRIES) break;
        try {
          const content = await backend.complete(request);
          trace?.log("llm_call", { stage, provider: backend.name, model: backend.model, ok: true, fallbacks: attempts.length });
          return { content, provider: backend.name, model: backend.model };
        } catch (err) {
          attempts.push({ provider: backend.name, model: backend.model, status: err.status ?? null, error: err.message });
          const key = downKey(backend, err);
          if (key) down.add(key);
          trace?.log("llm_fallback", { stage, provider: backend.name, model: backend.model, status: err.status ?? null, error: err.message, skipped_for_run: key });
        }
      }
      throw new NoProviderAvailable(stage, attempts);
    },
  };
}

// Build the route table from environment-style keys. Only call this server-side.
// opts: { budget, sleep } shared by every backend of one run (http.js).
//
// Order (each provider only when its key is set; every model id can be changed with a Worker var, no code change):
//   1. Claude:  ANTHROPIC_MODEL (default claude-opus-5-5), then ANTHROPIC_FALLBACK_MODELS (default claude-sonnet-5-5)
//   2. Mistral: MISTRAL_SMALL_MODEL / MISTRAL_OBJECTOR_MODEL, then MISTRAL_FALLBACK_MODELS
//   3. Groq:    GROQ_MODEL (default openai/gpt-oss-120b), then GROQ_FALLBACK_MODELS (each model has its own rate limit)
// The *_FALLBACK_MODELS vars are comma-separated; set one to "" to turn that provider's fallbacks off.
// A model the account can't use fails once (404) and is skipped for the rest of the run (createLLM).
export const DEFAULT_FALLBACKS = {
  anthropic: ["claude-sonnet-5-5"],
  mistral: ["open-mistral-nemo"],
  groq: ["openai/gpt-oss-20b", "llama-3.1-8b-instant", "qwen/qwen3-32b"],
};
const list = (v, fallback) => (v == null ? fallback : String(v).split(",").map(x => x.trim()).filter(Boolean));

export function routesFromEnv(env = {}, fetchImpl, { budget, sleep } = {}) {
  const opts = { fetchImpl, budget, sleep };
  const claude = env.ANTHROPIC_API_KEY
    ? [env.ANTHROPIC_MODEL || DEFAULT_CLAUDE_MODEL, ...list(env.ANTHROPIC_FALLBACK_MODELS, DEFAULT_FALLBACKS.anthropic)]
        .map(model => anthropicBackend({ apiKey: env.ANTHROPIC_API_KEY, model, ...opts }))
    : [];
  const mistral = model => mistralBackend({ apiKey: env.MISTRAL_API_KEY, model, ...opts });
  const mistralExtra = env.MISTRAL_API_KEY ? list(env.MISTRAL_FALLBACK_MODELS, DEFAULT_FALLBACKS.mistral).map(mistral) : [];
  const small = env.MISTRAL_API_KEY ? [mistral(env.MISTRAL_SMALL_MODEL || "mistral-small-latest")] : [];
  const strong = env.MISTRAL_API_KEY ? [mistral(env.MISTRAL_OBJECTOR_MODEL || "mistral-medium-latest")] : [];
  const groq = env.GROQ_API_KEY
    ? [env.GROQ_MODEL || "openai/gpt-oss-120b", ...list(env.GROQ_FALLBACK_MODELS, DEFAULT_FALLBACKS.groq)]
        .map(model => groqBackend({ apiKey: env.GROQ_API_KEY, model, ...opts }))
    : [];
  return {
    default: [...claude, ...groq, ...small, ...mistralExtra],
    extract: [...claude, ...small, ...mistralExtra, ...groq],
    classify: [...claude, ...small, ...mistralExtra, ...groq],
    objector: [...claude, ...strong, ...small, ...mistralExtra, ...groq],
  };
}

// Structured output: the model must return an object wrapper such as {"claims": [...]}.
// A bare array (or anything else) is treated as malformed and yields null, so the
// caller abstains instead of guessing.
export function parseWrapped(content, key) {
  let obj;
  try {
    obj = JSON.parse(stripFences(content));
  } catch {
    return null;
  }
  if (!obj || typeof obj !== "object" || Array.isArray(obj)) return null;
  return Array.isArray(obj[key]) ? obj[key] : null;
}

function stripFences(s) {
  return String(s).trim().replace(/^```(?:json)?\s*/i, "").replace(/\s*```$/, "");
}
