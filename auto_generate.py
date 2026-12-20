import os
import re
import json
import urllib.request
from pathlib import Path
from datetime import datetime
import build_site

API_KEY = os.environ["GEMINI_API_KEY"]
MODEL = "models/gemini-3.5-flash-lite"
TOPICS_FILE = Path("topics.txt")
CONTENT_DIR = Path("content")

def slugify(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    return re.sub(r"[\s-]+", "-", text).strip("-")[:70]

def generate_guide(topic: str) -> str:
    month_year = datetime.now().strftime("%B %Y")
    prompt = f"""Write a plain-language, SEO- and AI-search-friendly Indian law guide on: "{topic}".
Use current Indian law in force as of December 2026:
- For employment/labour topics, apply the four Labour Codes (Code on Wages, Industrial Relations Code, Code on Social Security, OSH Code) and note where Central/State Rules govern.
- For criminal law/procedure, use BNS, BNSS, and BSA (never cite repealed IPC/CrPC/IEA as current law).

Output STRICTLY in this Markdown format with frontmatter:
---
title: <Clear SEO title matching what an employer, employee, or citizen searches>
description: <1-sentence meta description under 155 characters>
category: <Labour Law | Criminal Procedure | Civil Process | Constitutional Law>
updated: {month_year}
---

> **Direct answer:** <2-3 plain-language sentences answering the exact question immediately.>

## Step-by-Step Process
1. ...
2. ...
3. ...

## Current Law & Key Authorities
- **<Exact statutory section>:** ...
- **<Verified landmark or High Court/Supreme Court judgment if sure, otherwise exact rule/threshold>:** ...

## Frequently Asked Questions
- **<Real search question>?** <Crisp 1-2 sentence answer.>
- **<Real search question>?** <Crisp 1-2 sentence answer.>

Do not invent case citations or fake case numbers. Use British English (labour, organisation, programme)."""

    url = f"https://generativelanguage.googleapis.com/v1beta/{MODEL}:generateContent?key={API_KEY}"
    payload = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:markdown|md)?\n", "", text)
        text = re.sub(r"\n```$", "", text)
    return text.strip()

def main():
    if not TOPICS_FILE.exists():
        print("No topics.txt found.")
        return
    lines = [l.strip() for l in TOPICS_FILE.read_text(encoding="utf-8").splitlines() if l.strip()]
    if not lines:
        print("Queue empty—add more topics to topics.txt.")
        return

    topic = lines[0]
    slug = slugify(topic)
    out_file = CONTENT_DIR / f"{slug}.md"
    print(f"Generating guide for: {topic}")

    CONTENT_DIR.mkdir(exist_ok=True)
    md = generate_guide(topic)
    out_file.write_text(md, encoding="utf-8")

    # Pop processed topic from queue
    TOPICS_FILE.write_text("\n".join(lines[1:]) + ("\n" if lines[1:] else ""), encoding="utf-8")

    # Rebuild HTML pages, index.html, and sitemap.xml
    build_site.build()
    print(f"Published {out_file}")

if __name__ == "__main__":
    main()
