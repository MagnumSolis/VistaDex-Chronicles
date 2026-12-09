// 10 Dec 2026 outage: Mistral answered every call with HTTP 402 (unpaid bill) and Groq's free tier with 429,
// so claims, competitors and Big Tech came back empty. Claude (Anthropic Messages API) is now a backend,
// every provider has more fallback models, and a provider that is down is skipped for the rest of the run
// instead of spending the run's call budget on it again.
import { test } from "node:test";
import assert from "node:assert/strict";
import { createLLM, routesFromEnv, ProviderError, NoProviderAvailable } from "../prototype/core/providers/llm.js";
import { anthropicBackend } from "../prototype/core/providers/anthropic.js";

const json = (status, body) => new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });

test("Claude backend: Messages API request shape, system prompt top-level, text blocks joined", async () => {
  const calls = [];
  const fetchImpl = async (url, init) => { calls.push({ url, init }); return json(200, { content: [{ type: "thinking", thinking: "" }, { type: "text", text: '{"claims":' }, { type: "text", text: "[]}" }], stop_reason: "end_turn" }); };
  const b = anthropicBackend({ apiKey: "test-key", model: "claude-opus-5-5", fetchImpl });
  const out = await b.complete({ json: true, messages: [{ role: "system", content: "Return JSON." }, { role: "user", content: "idea" }], temperature: 0, maxTokens: 1500 });
  assert.equal(out, '{"claims":[]}');
  assert.equal(calls[0].url, "https://api.anthropic.com/v1/messages");
  const h = calls[0].init.headers;
  assert.equal(h["x-api-key"], "test-key");
  assert.ok(h["anthropic-version"]);
  const body = JSON.parse(calls[0].init.body);
  assert.equal(body.model, "claude-opus-5-5");
  assert.equal(body.system, "Return JSON.");
  assert.deepEqual(body.messages, [{ role: "user", content: "idea" }]);
  assert.ok(!("temperature" in body), "sampling parameters are not sent");
  assert.ok(body.max_tokens >= 1500);
});

test("Claude backend: a refusal, a cut-off reply or an error status is a ProviderError (the chain moves on)", async () => {
  const replies = [
    json(200, { content: [], stop_reason: "refusal" }),
    json(200, { content: [{ type: "text", text: '{"cla' }], stop_reason: "max_tokens" }),
    json(400, { type: "error", error: { type: "invalid_request_error", message: "Your credit balance is too low" } }),
  ];
  const b = anthropicBackend({ apiKey: "k", fetchImpl: async () => replies.shift() });
  for (let i = 0; i < 3; i++) await assert.rejects(b.complete({ messages: [{ role: "user", content: "x" }] }), ProviderError);
});

test("a provider that is down for billing or auth is tried once per run, then skipped", async () => {
  let mistralCalls = 0;
  const mistral = { name: "mistral", model: "m", complete: async () => { mistralCalls++; throw new ProviderError("mistral", 402, "HTTP 402 Please resolve your last payment"); } };
  const mistral2 = { name: "mistral", model: "m2", complete: async () => { mistralCalls++; throw new ProviderError("mistral", 402, "HTTP 402"); } };
  const groq = { name: "groq", model: "g", complete: async () => '{"ok":[]}' };
  const llm = createLLM({ default: [mistral, mistral2, groq] });
  for (let i = 0; i < 3; i++) assert.equal((await llm.complete("classify", {})).provider, "groq");
  assert.equal(mistralCalls, 1, "a 402 marks the whole account down: its other models are skipped too");
});

test("a rate-limited model is skipped for the rest of the run; the provider's other models still get tried", async () => {
  const seen = [];
  const mk = (name, model, fn) => ({ name, model, complete: async () => { seen.push(model); return fn(); } });
  const llm = createLLM({ default: [
    mk("groq", "gpt-oss-120b", () => { throw new ProviderError("groq", 429, "HTTP 429 Rate limit"); }),
    mk("groq", "gpt-oss-20b", () => '{"ok":[]}'),
  ] });
  await llm.complete("classify", {});
  await llm.complete("classify", {});
  assert.deepEqual(seen, ["gpt-oss-120b", "gpt-oss-20b", "gpt-oss-20b"]);
});

test("when every provider is down the stage still gets NoProviderAvailable (it abstains, as before)", async () => {
  const llm = createLLM({ default: [{ name: "a", model: "a", complete: async () => { throw new ProviderError("a", 401, "bad key"); } }] });
  await assert.rejects(llm.complete("extract", {}), NoProviderAvailable);
  await assert.rejects(llm.complete("extract", {}), NoProviderAvailable);
});

test("routesFromEnv: Claude first when ANTHROPIC_API_KEY is set, then Mistral, then every Groq model", () => {
  const env = { ANTHROPIC_API_KEY: "a", MISTRAL_API_KEY: "m", GROQ_API_KEY: "g" };
  const r = routesFromEnv(env);
  const names = chain => chain.map(b => `${b.name}:${b.model}`);
  assert.deepEqual(names(r.classify).slice(0, 2), ["anthropic:claude-opus-5-5", "anthropic:claude-sonnet-5-5"]);
  assert.ok(names(r.classify).includes("mistral:mistral-small-latest"));
  assert.ok(names(r.classify).filter(n => n.startsWith("groq:")).length >= 2, "Groq has fallback models");
  assert.equal(r.objector[0].model, "claude-opus-5-5");
  // Models are configurable without a code change.
  const custom = routesFromEnv({ ANTHROPIC_API_KEY: "a", ANTHROPIC_MODEL: "claude-haiku-5-5", ANTHROPIC_FALLBACK_MODELS: "", GROQ_API_KEY: "g", GROQ_FALLBACK_MODELS: "x,y" });
  assert.deepEqual(names(custom.classify), ["anthropic:claude-haiku-5-5", "groq:openai/gpt-oss-120b", "groq:x", "groq:y"]);
});

test("routesFromEnv without a Claude key keeps the old order (Mistral, then Groq)", () => {
  const r = routesFromEnv({ MISTRAL_API_KEY: "m", GROQ_API_KEY: "g" });
  assert.equal(r.classify[0].name, "mistral");
  assert.ok(r.classify.some(b => b.name === "groq"));
  assert.deepEqual(routesFromEnv({}).classify, []);
});

test("any failing model is tried once per run, so fallbacks can't spend the run's call budget", async () => {
  const tries = {};
  const failing = model => ({ name: "groq", model, complete: async () => { tries[model] = (tries[model] || 0) + 1; throw new ProviderError("groq", 500, "HTTP 500"); } });
  const llm = createLLM({ default: ["a", "b", "c", "d"].map(failing) });
  for (let i = 0; i < 5; i++) await assert.rejects(llm.complete("classify", {}), NoProviderAvailable);
  assert.deepEqual(tries, { a: 1, b: 1, c: 1, d: 1 });
});

test("each call tries at most 3 fresh models; the next call continues down the list", async () => {
  const seen = [];
  const mk = (model, ok) => ({ name: "p" + model, model, complete: async () => { seen.push(model); if (ok) return "{}"; throw new ProviderError("p", 500, "HTTP 500"); } });
  const llm = createLLM({ default: [mk("a"), mk("b"), mk("c"), mk("d", true)] });
  await assert.rejects(llm.complete("classify", {}), NoProviderAvailable);
  assert.equal((await llm.complete("classify", {})).model, "d");
  assert.deepEqual(seen, ["a", "b", "c", "d"]);
});
