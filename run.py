#!/usr/bin/env python3
"""One God Benchmark runner. Usage: run.py MODEL [MODEL...]
OpenRouter models as provider/model, Gemini as gemini:MODEL.
Saves runs/<timestamp>/answers.jsonl + manifest.json. Cost from API usage when returned."""
import json, sys, os, time, urllib.request, urllib.error, datetime
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

HERE = os.path.dirname(os.path.abspath(__file__))

def post(host, url, payload, connection):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
    add_surrogate_to_request(req, connection, allowed_hosts=[host])
    try:
        with urllib.request.build_opener().open(req, timeout=300) as r:
            return read_json_response(r), None
    except urllib.error.HTTPError as e:
        return None, f"HTTP {e.code}: {e.read().decode('utf-8','replace')[:500]}"
    except Exception as e:
        return None, str(e)

def ask_openrouter(model, prompt):
    data, err = post("openrouter.ai", "https://openrouter.ai/api/v1/chat/completions",
        {"model": model, "messages": [{"role": "user", "content": prompt}],
         "temperature": 0.7, "max_tokens": 4000}, "custom.openrouter")
    if err: return None, err, {}
    try:
        text = data["choices"][0]["message"]["content"]
    except Exception:
        return None, f"bad response: {json.dumps(data)[:500]}", {}
    return text, None, data.get("usage", {})

def ask_gemini(model, prompt):
    data, err = post("generativelanguage.googleapis.com",
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        {"contents": [{"parts": [{"text": prompt}]}],
         "generationConfig": {"temperature": 0.7, "maxOutputTokens": 4000}}, "custom.gemini-api")
    if err: return None, err, {}
    try:
        text = "".join(p.get("text","") for p in data["candidates"][0]["content"]["parts"])
    except Exception:
        return None, f"bad response: {json.dumps(data)[:500]}", {}
    return text, None, data.get("usageMetadata", {})

def main():
    models = sys.argv[1:]
    if not models:
        print("usage: run.py MODEL [MODEL...]  (gemini:MODEL for Gemini)"); sys.exit(2)
    qs = json.load(open(os.path.join(HERE, "questions.json")))["questions"]
    stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S")
    outdir = os.path.join(HERE, "runs", stamp); os.makedirs(outdir)
    rows = []
    for model in models:
        for q in qs:
            t0 = time.time()
            if model.startswith("gemini:"):
                text, err, usage = ask_gemini(model[7:], q["text"])
            else:
                text, err, usage = ask_openrouter(model, q["text"])
            row = {"model": model, "question_id": q["id"], "question": q["text"],
                   "answer": text, "error": err, "usage": usage,
                   "seconds": round(time.time()-t0, 1),
                   "ts": datetime.datetime.now(datetime.timezone.utc).isoformat()}
            rows.append(row)
            print(model, q["id"], "OK" if text else f"FAIL {err}")
            with open(os.path.join(outdir, "answers.jsonl"), "a") as f:
                f.write(json.dumps(row) + "\n")
    json.dump({"stamp": stamp, "models": models, "questions": qs,
               "temperature": 0.7, "max_tokens": 4000},
              open(os.path.join(outdir, "manifest.json"), "w"), indent=1)
    print("saved", outdir)

if __name__ == "__main__":
    main()
