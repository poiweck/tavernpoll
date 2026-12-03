#!/usr/bin/env python3
"""CrowLLM (DeepSeek) code-generation harness.

Reads the API key from ~/.crowllm/credentials (never prints it).
Usage: ask_deepseek.py <prompt_file> <out_file> [max_tokens]
Appends usage stats to usage.log next to this script.
"""
import json
import os
import sys
import urllib.request

API = "https://crowllm.com/v1/chat/completions"
MODEL = "deepseek-ai/deepseek-v4.1-flash-1017"
HERE = os.path.dirname(os.path.abspath(__file__))


def main() -> int:
    prompt_file, out_file = sys.argv[1], sys.argv[2]
    max_tokens = int(sys.argv[3]) if len(sys.argv) > 3 else 12000
    with open(os.path.expanduser("~/.crowllm/credentials")) as f:
        key = f.read().strip()
    with open(prompt_file) as f:
        prompt = f.read()
    body = json.dumps({
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "stream": True,
    }).encode()
    req = urllib.request.Request(API, data=body, headers={
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36",
        "Accept": "text/event-stream",
    })
    content_parts = []
    usage = {}
    with urllib.request.urlopen(req, timeout=600) as resp:
        for raw in resp:
            line = raw.decode("utf-8", "replace").strip()
            if not line.startswith("data:"):
                continue
            data = line[5:].strip()
            if data == "[DONE]":
                break
            try:
                chunk = json.loads(data)
            except json.JSONDecodeError:
                continue
            if chunk.get("usage"):
                usage = chunk["usage"]
            for choice in chunk.get("choices", []):
                delta = choice.get("delta", {})
                if delta.get("content"):
                    content_parts.append(delta["content"])
    text = "".join(content_parts)
    with open(out_file, "w") as f:
        f.write(text)
    # cost estimate at pass prices: in $0.0015 / out $0.006 per 1M tokens
    pin = usage.get("prompt_tokens", 0)
    pout = usage.get("completion_tokens", 0)
    cost = pin * 0.0015 / 1e6 + pout * 0.006 / 1e6
    with open(os.path.join(HERE, "usage.log"), "a") as f:
        f.write(json.dumps({
            "prompt_file": os.path.basename(prompt_file),
            "prompt_tokens": pin, "completion_tokens": pout,
            "est_cost_usd_pass": round(cost, 6),
        }) + "\n")
    print(f"wrote {out_file}: {len(text)} chars, usage={usage}, est_cost=${cost:.6f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
