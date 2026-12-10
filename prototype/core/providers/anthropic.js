// ── anthropic.js — Claude (Anthropic Messages API) as an LLM backend ──
// Added after the 10 Dec 2026 outage (Mistral HTTP 402, Groq HTTP 429). Same contract as the other backends:
// complete({ messages, json, maxTokens }) → the reply text, or a ProviderError so llm.js moves to the next one.
//
// Plain fetch through http.js, not the Anthropic SDK, on purpose: the repository has no runtime dependencies
// (the Worker deploy installs none), and every outgoing call must count against the run's call budget and
// deadline (Cloudflare allows 50 calls per request). Switching to @anthropic-ai/sdk later means adding it as a
// dependency, installing it in the deploy job, and passing resilientFetch as the SDK's `fetch` option.
import { resilientFetch } from "./http.js";
import { ProviderError } from "./llm.js";

export const ANTHROPIC_URL = "https://api.anthropic.com/v1/messages";
export const ANTHROPIC_VERSION = "2023-06-01";
export const DEFAULT_CLAUDE_MODEL = "claude-opus-5-5";
// Thinking is always on for current Claude models; it counts against max_tokens, so leave room above the
// reply length a stage asks for (a cut-off reply is malformed JSON).
const MIN_MAX_TOKENS = 8000;

export function anthropicBackend({ apiKey, model = DEFAULT_CLAUDE_MODEL, effort = "low", fetchImpl, budget, sleep } = {}) {
  const call = resilientFetch(fetchImpl, { budget, sleep });
  return {
    name: "anthropic",
    model,
    async complete({ messages = [], maxTokens = 1500 }) {
      // The Messages API takes the system prompt as a top-level field, not as a message. Sampling parameters
      // (temperature) are not sent: newer API versions reject them. JSON comes from the prompt ("Return a JSON
      // object ...") and parseWrapped in llm.js, which strips code fences; no assistant prefill (not supported).
      const system = messages.filter(m => m.role === "system").map(m => m.content).join("\n\n");
      const turns = messages.filter(m => m.role !== "system").map(m => ({ role: m.role, content: m.content }));
      const body = {
        model,
        max_tokens: Math.max(MIN_MAX_TOKENS, maxTokens),
        messages: turns,
        // Classification and extraction: low effort keeps each call fast enough for the run deadline.
        output_config: { effort },
        ...(system ? { system } : {}),
      };
      let res;
      try {
        res = await call(ANTHROPIC_URL, {
          method: "POST",
          headers: { "Content-Type": "application/json", "x-api-key": apiKey, "anthropic-version": ANTHROPIC_VERSION },
          body: JSON.stringify(body),
        });
      } catch (err) {
        throw new ProviderError("anthropic", 0, `network error: ${err.message}`);
      }
      if (!res.ok) {
        // 400 invalid_request (including "credit balance is too low"), 401 bad key, 403 permission,
        // 404 unknown model, 429 rate limit, 529 overloaded. The body never contains the key, but strip it anyway.
        const detail = (await res.text().catch(() => "")).split(apiKey).join("[redacted]");
        throw new ProviderError("anthropic", res.status, `HTTP ${res.status} ${detail.slice(0, 200)}`);
      }
      const data = await res.json();
      if (data?.stop_reason === "refusal") throw new ProviderError("anthropic", 200, "refusal");
      if (data?.stop_reason === "max_tokens") throw new ProviderError("anthropic", 200, "reply cut off at max_tokens");
      const text = (data?.content || []).filter(b => b?.type === "text").map(b => b.text).join("");
      if (!text) throw new ProviderError("anthropic", 200, "empty completion");
      return text;
    },
  };
}
