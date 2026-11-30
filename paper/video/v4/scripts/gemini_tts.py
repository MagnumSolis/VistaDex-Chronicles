# Gemini TTS: python3 gemini_tts.py MODEL VOICE OUT.wav TEXTFILE [STYLEFILE]
import sys, json, base64, wave, urllib.request, ssl, os, time
model, voice, out, textf = sys.argv[1:5]
style = open(sys.argv[5]).read().strip() if len(sys.argv) > 5 else ""
key = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../secrets", os.environ.get("GKEY", "gemini.key"))).read().strip()
text = open(textf).read().strip()
mode = os.environ.get("STYLE_MODE", "prefix")
prompt = (style + "\n\n" + text) if (style and mode == "prefix") else text
body = {**({"systemInstruction": {"parts": [{"text": style}]}} if (style and mode == "system") else {}), "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseModalities": ["AUDIO"],
                             "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
ctx = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt") if os.path.exists("/root/.ccr/ca-bundle.crt") else None
req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
    data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": key})
t0 = time.time()
try:
    r = json.load(urllib.request.urlopen(req, context=ctx, timeout=300))
except urllib.error.HTTPError as e:
    print("HTTP", e.code, e.read().decode()[:400]); sys.exit(1)
part = r["candidates"][0]["content"]["parts"][0]["inlineData"]
pcm = base64.b64decode(part["data"]); rate = 24000
if "rate=" in part.get("mimeType", ""): rate = int(part["mimeType"].split("rate=")[1].split(";")[0])
with wave.open(out, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(pcm)
print(out, f"{len(pcm)/2/rate:.1f}s", part.get("mimeType"), f"{time.time()-t0:.0f}s api")
