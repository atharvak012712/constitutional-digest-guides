import os
import re
from pathlib import Path

BASE_URL = "https://atharvak012712.github.io/constitutional-digest-guides"
CONTENT_DIR = Path("content")
OUT_DIR = Path("docs")

STYLE = """
<style>
  :root { --bg: #fafaf9; --card: #ffffff; --text: #1c1917; --muted: #57534e; --accent: #b91c1c; --border: #e7e5e4; }
  * { box-sizing: border-box; }
  body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: var(--bg); color: var(--text); margin: 0; line-height: 1.65; }
  .wrap { max-width: 760px; margin: 0 auto; padding: 28px 18px 60px; }
  header { border-bottom: 1px solid var(--border); padding-bottom: 14px; margin-bottom: 24px; display: flex; justify-content: space-between; align-items: center; }
  header a { text-decoration: none; color: var(--text); font-weight: 700; letter-spacing: -0.02em; }
  .badge { font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.06em; }
  h1 { font-size: 1.85rem; line-height: 1.25; margin: 0 0 12px; }
  h2 { font-size: 1.25rem; margin: 28px 0 10px; border-bottom: 1px solid var(--border); padding-bottom: 4px; }
  p, li { color: #292524; }
  .summary { background: #fff7ed; border-left: 4px solid var(--accent); padding: 14px 16px; border-radius: 6px; margin: 18px 0 24px; }
  .yt-box { background: var(--card); border: 1px solid var(--border); border-left: 4px solid #dc2626; border-radius: 8px; padding: 14px 16px; margin: 26px 0; display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; }
  .yt-box a { background: #dc2626; color: #fff; text-decoration: none; padding: 8px 14px; border-radius: 6px; font-weight: 600; font-size: 14px; }
  .card { background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 16px 18px; margin-bottom: 14px; }
  .card a { text-decoration: none; color: var(--text); font-weight: 700; font-size: 1.05rem; }
  .card p { margin: 6px 0 0; font-size: 0.92rem; color: var(--muted); }
  footer { margin-top: 44px; padding-top: 16px; border-top: 1px solid var(--border); font-size: 0.85rem; color: var(--muted); }
</style>
"""

def parse_md(text):
    meta = {}
    body = text
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            for line in parts[1].strip().splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip()
            body = parts[2].strip()
    return meta, body

def md_to_html(md):
    lines = md.splitlines()
    out, in_ul, in_ol = [], False, False
    def close_lists():
        nonlocal in_ul, in_ol
        if in_ul: out.append("</ul>"); in_ul = False
        if in_ol: out.append("</ol>"); in_ol = False
    def inline(s):
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)
        return s
    for line in lines:
        s = line.strip()
        if not s:
            close_lists(); continue
        if s.startswith("## "):
            close_lists(); out.append(f"<h2>{inline(s[3:])}</h2>")
        elif s.startswith("> "):
            close_lists(); out.append(f"<div class='summary'>{inline(s[2:])}</div>")
        elif re.match(r"^\d+\.\s+", s):
            if in_ul: out.append("</ul>"); in_ul = False
            if not in_ol: out.append("<ol>"); in_ol = True
            out.append(f"<li>{inline(re.sub(r'^\d+\.\s+', '', s))}</li>")
        elif s.startswith("- ") or s.startswith("* "):
            if in_ol: out.append("</ol>"); in_ol = False
            if not in_ul: out.append("<ul>"); in_ul = True
            out.append(f"<li>{inline(s[2:])}</li>")
        else:
            close_lists(); out.append(f"<p>{inline(s)}</p>")
    close_lists()
    return "\n".join(out)

def build():
    OUT_DIR.mkdir(exist_ok=True)
    pages = []
    for path in sorted(CONTENT_DIR.glob("*.md")):
        meta, body = parse_md(path.read_text(encoding="utf-8"))
        slug = path.stem
        yt_html = ""
        if meta.get("youtube_url"):
            yt_html = f"""
            <div class="yt-box">
              <div><strong>Watch the 60-second explanation</strong><br><span style="font-size:13px;color:#57534e;">{meta.get('youtube_title', 'Constitutional Digest')}</span></div>
              <a href="{meta['youtube_url']}" target="_blank" rel="noopener">Watch on YouTube &rarr;</a>
            </div>"""
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{meta.get('title', slug)} | Constitutional Digest</title>
  <meta name="description" content="{meta.get('description', '')}">
  <link rel="canonical" href="{BASE_URL}/{slug}.html">
  {STYLE}
</head>
<body>
  <div class="wrap">
    <header>
      <a href="index.html">Constitutional Digest</a>
      <span class="badge">{meta.get('category', 'Indian Law Guide')}</span>
    </header>
    <article>
      <h1>{meta.get('title', slug)}</h1>
      <p style="font-size:0.88rem;color:#57534e;margin-top:-6px;">Last updated: {meta.get('updated', 'December 2026')} &bull; Plain-language educational guide</p>
      {md_to_html(body)}
      {yt_html}
    </article>
    <footer>For educational purposes only; not legal advice. Laws referenced are in force in India as amended up to 2026.</footer>
  </div>
</body>
</html>"""
        (OUT_DIR / f"{slug}.html").write_text(html, encoding="utf-8")
        pages.append((slug, meta))

    cards = "\n".join(
        f"""<div class="card"><span class="badge">{m.get('category','Guide')}</span><br><a href="{s}.html">{m.get('title',s)}</a><p>{m.get('description','')}</p></div>"""
        for s, m in pages
    )
    index_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>Constitutional Digest — Plain-Language Indian Law Guides</title>
  <meta name="description" content="Clear, up-to-date guides on Indian law under BNS, BNSS, and the Constitution, paired with Constitutional Digest explainers.">
  {STYLE}
</head>
<body>
  <div class="wrap">
    <header><a href="index.html">Constitutional Digest</a><span class="badge">Indian Law Library</span></header>
    <h1>Plain-Language Indian Law Guides</h1>
    <p style="color:#57534e;margin-bottom:24px;">Short, current answers under the BNS, BNSS, BSA, and the Constitution of India—linked to our YouTube explainers.</p>
    {cards}
    <footer>Constitutional Digest &bull; Educational resources only, not legal advice.</footer>
  </div>
</body>
</html>"""
    (OUT_DIR / "index.html").write_text(index_html, encoding="utf-8")

    urls = "\n".join(f"  <url><loc>{BASE_URL}/{s}.html</loc></url>" for s, _ in pages)
    sitemap = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>{BASE_URL}/index.html</loc></url>
{urls}
</urlset>"""
    (OUT_DIR / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    print(f"Built {len(pages)} pages into {OUT_DIR}/")

if __name__ == "__main__":
    build()