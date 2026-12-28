"""Builds the blog, the lists on the home page and CV, the sitemap, the feed and llms.txt.

Run `python3 build.py` after changing anything in posts/ or data/, then commit the result.
"""
import json
import re
from datetime import date, datetime
from html import escape, unescape
from pathlib import Path

ROOT = Path(__file__).parent
SITE = "https://joshuaboladuro.com"
PERSON = {"@type": "Person", "@id": f"{SITE}/#joshua", "name": "Joshua Boladuro", "url": f"{SITE}/"}


def read_post(path):
    head, body = path.read_text().split("\n---\n", 1)
    post = dict(line.split(": ", 1) for line in head.splitlines())
    post.update(slug=path.stem, body=body.strip(), url=f"/blog/{path.stem}/")
    post.setdefault("updated", post["date"])
    if "{models}" in body:
        add_models(post)
    words = len(re.sub(r"<[^>]+>", " ", body).split())
    post.setdefault("minutes", max(1, round(words / 220)))
    return post


def add_models(post):
    """Fills in the list of models and the counts from data/models.json."""
    models = json.loads((ROOT / "data" / "models.json").read_text())
    counts = {
        "{count}": len(models),
        "{publishers}": len({m["publisher"] for m in models}),
        "{added}": sum("added" in m for m in models),
    }
    for key in ("summary", "body"):
        for name, number in counts.items():
            post[key] = post[key].replace(name, str(number))
    post["body"] = post["body"].replace("{models}", model_table(models))


def model_table(models):
    rows = []
    for m in models:
        name = f'<a href="{m["url"]}">{escape(m["name"])}</a>' if m["url"] else f'<b>{escape(m["name"])}</b>'
        new = "<mark>New</mark>" if "added" in m else ""
        total, _, active = m["size"].partition(" (")
        detail = f'{m["cls"]}, {active.rstrip(")")}' if active else m["cls"]
        rows.append(
            f'<tr data-class="{m["cls"]}"><td>{name}<small>{escape(m["publisher"])}{new}</small></td><td>{total}<small>{detail}</small></td>'
            f'<td>{escape(m["use"])}<small>{m["year"]}</small></td><td>{escape(m["licence"])}</td><td>{m["api"] or "–"}</td></tr>'
        )
    return f"""<div class="find" hidden><input id="model-search" type="search" placeholder="Search by model, publisher or licence" aria-label="Search the models">
<div><button type="button" data-size="" aria-pressed="true">All</button><button type="button" data-size="SLM" aria-pressed="false">Small</button><button type="button" data-size="MLM" aria-pressed="false">Medium</button><button type="button" data-size="LLM" aria-pressed="false">Large</button><output id="model-count">{len(models)} models</output></div></div>
<table class="models"><thead><tr><th>Model</th><th>Parameters</th><th>Use</th><th>Licence</th><th>API</th></tr></thead><tbody>
{"".join(chr(10) + row for row in rows).strip()}
</tbody></table>
<script src="/site/models.js" defer></script>"""


def nice(day):
    d = date.fromisoformat(day)
    return f"{d.day} {d:%B %Y}"


def fill(text, name, html):
    pattern = re.compile(rf"(<!--{name}-->).*?(<!--/{name}-->)", re.S)
    if not pattern.search(text):
        raise SystemExit(f"index.html has no {name} marker")
    return pattern.sub(lambda m: m[1] + html + m[2], text)


def card(post, level="h3"):
    style = f' style="object-position:{post["focus"]}"' if "focus" in post else ""
    return (
        f'<article class="card"><img loading="lazy" src="/img/{post["image"]}.webp" alt="{escape(post["alt"])}"{style}>'
        f'<{level}><a href="{post["url"]}">{escape(post["title"], False)}</a></{level}><p>{escape(post["summary"], False)}</p>'
        f'<time datetime="{post["date"]}">{nice(post["date"])}</time></article>'
    )


def page(title, description, path, main, data, image="share.jpg", kind="website"):
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#dff0fb">
<title>{escape(title, False)}</title>
<meta name="description" content="{escape(description)}">
<meta name="author" content="Joshua Boladuro">
<link rel="canonical" href="{SITE}{path}">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/img/icon.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="/img/icon.png">
<link rel="alternate" type="application/rss+xml" title="Joshua Boladuro's blog" href="/feed.xml">
<meta property="og:type" content="{kind}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:image" content="{SITE}/img/{image}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>
<link rel="preload" href="/site/figtree.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/site/site.css">
<link rel="stylesheet" href="/blog/blog.css">
</head>
<body>
<header><div class="wrap"><a class="name" href="/">Joshua Boladuro</a><nav aria-label="Main"><a href="/blog/">Blog</a><a href="/#cv">CV</a><a href="/#contact">Contact</a></nav></div></header>
{main}
<footer><div class="wrap">Joshua Boladuro, AI Engineer, United Kingdom. This is a personal website and the views on it are his own. <button type="button" class="ckset" data-cookies>Cookie settings</button></div></footer>
<script src="/site/cookies.js" defer></script>
<script src="/site/menu.js" defer></script>
</body>
</html>
"""


def embed(post):
    if post.get("embed") == "no":
        return ""
    address = post["linkedin"].replace("/feed/", "/embed/feed/").rstrip("/")
    return (
        f'<div class="li" data-embed="{address}"><p>This is where my LinkedIn post shows. LinkedIn sets its own cookies when it loads.</p>'
        '<button type="button" class="btn" data-show-post>Show the post here</button></div>\n'
    )


def post_page(post, others):
    data = {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": post["title"],
        "description": post["summary"],
        "datePublished": post["date"],
        "dateModified": post["updated"],
        "image": f"{SITE}/img/{post['image']}.webp",
        "keywords": post["topics"],
        "author": PERSON,
        "publisher": PERSON,
        "mainEntityOfPage": f"{SITE}{post['url']}",
        "sameAs": post["linkedin"],
    }
    when = f"First shared on LinkedIn on {nice(post['date'])}."
    if post["updated"] != post["date"]:
        when += f" Updated for this site on {nice(post['updated'])}."
    main = f"""<main class="wrap">
<article class="post">
<h1>{escape(post["title"], False)}</h1>
<p class="lead">{escape(post["summary"], False)}</p>
<p class="meta">By <a href="/">Joshua Boladuro</a>, {post["minutes"]} minute read. {when}</p>
<img class="cover{" whole" if post.get("shape") == "whole" else ""}" src="/img/{post["image"]}.webp" alt="{escape(post["alt"])}">
<div class="body">
{post["body"]}
</div>
<aside><h2>The original post</h2>
{embed(post)}<p><a class="btn" href="{post["linkedin"]}" target="_blank" rel="noopener">Open it on LinkedIn</a></p></aside>
</article>
<section class="more"><h2>Read next</h2><div class="cards">{"".join(card(o) for o in others)}</div></section>
</main>"""
    return page(f"{post['title']} | Joshua Boladuro", post["summary"], post["url"], main, data, f"{post['image']}.webp", "article")


def related(post, posts):
    topics = set(post["topics"].split(", "))
    rest = [p for p in posts if p is not post]
    return sorted(rest, key=lambda p: -len(topics & set(p["topics"].split(", "))))[:3]


def build_home(posts, cv):
    def when(entry, tag):
        return f"<{tag}>{entry['dates']}</{tag}>" if entry.get("dates") else ""

    def points(job):
        return "<ul>" + "".join(f"<li>{p}</li>" for p in job["points"]) + "</ul>"

    text = (ROOT / "index.html").read_text()
    text = fill(text, "latest", "".join(card(p) for p in posts[:3]))
    text = fill(text, "jobs", "".join(
        f'<article class="job"><h3>{j["title"]}</h3><p><span class="when">{j["company"]}</span>, '
        f'<span class="where">{j["dates"]}</span></p><p class="story">{j["story"]}</p></article>' for j in cv["jobs"]))
    text = fill(text, "certs", "".join(
        f'<li><h3>{c["name"]}</h3><p>{c["issuer"]}, {c["date"]}</p></li>' for c in cv["certifications"]))
    text = fill(text, "edu", "".join(
        f'<div><h3>{e["place"]}</h3><p>{e["course"]}</p>{f"<p><strong>{e['result']}</strong></p>" if e.get("result") else ""}{when(e, "p")}</div>'
        for e in cv["education"]))
    text = fill(text, "cvjobs", "".join(
        f'<div class="cvj" data-k="{"|".join(j["skills"])}"><h4>{j["title"]}, {j["company"]}</h4>'
        f'<small>{j["dates"]}</small>{points(j)}</div>' for j in cv["jobs"]))
    text = fill(text, "cvedu", "".join(
        f'<div class="cvj"><h4>{e["place"]}</h4>{when(e, "small")}{e["course"]}.{" " + e["result"] + "." if e.get("result") else ""}</div>'
        for e in cv["education"]))
    text = fill(text, "cvcerts", "".join(
        f'<div class="cvj"><h4>{c["name"]}</h4><small>{c["issuer"]}, {c["date"]}</small></div>'
        for c in cv["certifications"]))
    (ROOT / "index.html").write_text(text)


def build_blog(posts):
    for post in posts:
        folder = ROOT / "blog" / post["slug"]
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "index.html").write_text(post_page(post, related(post, posts)))
    about = "Joshua Boladuro writes about small language models, LLM evaluation, AI agents, his career in AI and running."
    data = {"@context": "https://schema.org", "@type": "Blog", "name": "Joshua Boladuro's blog", "description": about,
            "url": f"{SITE}/blog/", "author": PERSON,
            "blogPost": [{"@type": "BlogPosting", "headline": p["title"], "url": SITE + p["url"], "datePublished": p["date"]} for p in posts]}
    main = f"""<main class="wrap"><h1>Blog</h1>
<p class="lead">Joshua writes about small language models, evaluation and AI agents, as well as his career so far and the races he runs.</p>
<div class="cards all">{"".join(card(p, "h2") for p in posts)}</div></main>"""
    (ROOT / "blog" / "index.html").write_text(page("Blog | Joshua Boladuro, AI Engineer", about, "/blog/", main, data))


def build_cookies():
    body = (ROOT / "data" / "cookies.html").read_text().strip()
    main = f'<main class="wrap"><article class="post"><h1>Cookies</h1><div class="body">\n{body}\n</div></article></main>'
    data = {"@context": "https://schema.org", "@type": "WebPage", "name": "Cookies", "url": f"{SITE}/cookies/"}
    (ROOT / "cookies").mkdir(exist_ok=True)
    (ROOT / "cookies" / "index.html").write_text(
        page("Cookies | Joshua Boladuro", "How joshuaboladuro.com uses cookies, and how to change your choice.", "/cookies/", main, data))


def build_feeds(posts, cv):
    newest = max(p["updated"] for p in posts)
    urls = [("/", newest), ("/blog/", newest)] + [(p["url"], p["updated"]) for p in posts]
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{SITE}{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls) + "</urlset>\n")
    items = "".join(
        f"<item><title>{escape(p['title'])}</title><link>{SITE}{p['url']}</link><guid>{SITE}{p['url']}</guid>"
        f"<pubDate>{datetime.fromisoformat(p['date']):%a, %d %b %Y} 12:00:00 GMT</pubDate>"
        f"<description>{escape(p['summary'])}</description></item>\n" for p in posts)
    (ROOT / "feed.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>Joshua Boladuro</title><link>{SITE}/blog/</link>'
        f"<description>Small language models, LLM evaluation and AI agents</description><language>en-gb</language>\n{items}</channel></rss>\n")
    lines = [(ROOT / "data" / "about.md").read_text().strip(), "", "## Experience", ""]
    lines += [f"- {j['title']}, {j['company']}, {j['dates']}: {j['story']}" for j in cv["jobs"]]
    lines += ["", "## Certifications", ""] + [f"- {c['name']}, {c['issuer']}, {c['date']}" for c in cv["certifications"]]
    lines += ["", "## Blog posts", ""] + [f"- [{p['title']}]({SITE}{p['url']}): {unescape(p['summary'])}" for p in posts]
    (ROOT / "llms.txt").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    all_posts = sorted((read_post(p) for p in (ROOT / "posts").glob("*.html")), key=lambda p: p["date"], reverse=True)
    details = json.loads((ROOT / "data" / "cv.json").read_text())
    build_home(all_posts, details)
    build_blog(all_posts)
    build_cookies()
    build_feeds(all_posts, details)
    print(f"Built {len(all_posts)} posts")
