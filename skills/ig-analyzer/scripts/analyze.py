#!/usr/bin/env python3
"""ig-analyzer: compute the numbers for an Instagram account and its competitors
from a JSON data file.

Usage:
    python3 analyze.py data.json            # Markdown tables to stdout
    python3 analyze.py data.json --json     # the same results as JSON

No network and no third-party packages. Accepts numbers the way Instagram
prints them in any interface language: "12.3K", "1.2M", "12,345",
Arabic-Indic digits and Arabic number words.
"""

import argparse
import json
import re
import statistics
import sys

# The Arabic patterns below parse Instagram pages shown with an Arabic interface.
DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
MARKS = re.compile(r"[‎‏‪-‮⁦-⁩]")
MULT = [
    (re.compile(r"(مليون|ملايين|\bm\b|m$)", re.I), 1_000_000),
    (re.compile(r"(ألف|الف|آلاف|الاف|\bk\b|k$)", re.I), 1_000),
    (re.compile(r"(مليار|\bb\b|b$)", re.I), 1_000_000_000),
]
CTA_RE = re.compile(
    r"(علّ?ق|علق|اكتب|اكتبلي|كومنت|comment)\s*[«\"“']?\s*([^\s«»\"“”'.,،!؟]{2,20})",
    re.I,
)
OG_COUNTS = re.compile(
    r"([\d.,٫٬]+\s*[KkMm]?)\s*(?:likes?|تسجيلات? إعجاب|إعجاب)\s*[,،]\s*"
    r"([\d.,٫٬]+\s*[KkMm]?)\s*(?:comments?|تعليقات?|تعليق)",
    re.I,
)
OG_COMMENTS_ONLY = re.compile(r"([\d.,٫٬]+\s*[KkMm]?)\s*(?:comments?|تعليقات?|تعليق)", re.I)
OG_DATE = re.compile(r"(?:\bon|في)\s+([A-Z][a-z]+ \d{1,2}, \d{4})")


def num(value):
    """Turn an Instagram number string into a float. Returns None if there is no number."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    s = MARKS.sub("", str(value)).translate(DIGITS).strip()
    if not s or s in {"not available", "غير متاح", "-", "—", "n/a", "N/A"}:
        return None
    factor = 1
    for rx, f in MULT:
        if rx.search(s):
            factor = f
            s = rx.sub("", s)
            break
    s = s.replace("٬", "").replace("٫", ".").replace(" ", "")
    if factor > 1:
        s = s.replace(",", ".") if s.count(",") == 1 and "." not in s and len(s.split(",")[1]) <= 2 else s.replace(",", "")
    else:
        s = s.replace(",", "")
    m = re.search(r"\d+(?:\.\d+)?", s)
    if not m:
        return None
    return float(m.group(0)) * factor


def parse_og(og):
    out = {}
    if not og:
        return out
    text = MARKS.sub("", og)
    m = OG_COUNTS.search(text)
    if m:
        out["likes"] = num(m.group(1))
        out["comments"] = num(m.group(2))
    else:
        m2 = OG_COMMENTS_ONLY.search(text)
        if m2:
            out["comments"] = num(m2.group(1))
    d = OG_DATE.search(text)
    if d:
        out["date"] = d.group(1)
    q = text.find(': "')
    if q == -1:
        q = text.find(": “")
    if q != -1:
        cap = text[q + 3:].rstrip().rstrip(".").rstrip()
        if cap.endswith('"') or cap.endswith("”"):
            cap = cap[:-1]
        out["caption"] = cap.strip()
    return out


def first_line(text):
    if not text:
        return ""
    for line in text.splitlines():
        line = line.strip()
        if line:
            return line[:160]
    return ""


def detect_cta(caption):
    if not caption:
        return ""
    m = CTA_RE.search(caption)
    if m:
        return "comment keyword: " + m.group(2)
    low = caption.lower()
    if "احفظ" in caption or "save" in low:
        return "save"
    if "تابع" in caption or "follow" in low:
        return "follow"
    if "؟" in caption[-120:] or "?" in caption[-120:]:
        return "question"
    return ""


def median(values):
    vals = [v for v in values if v]
    return statistics.median(vals) if vals else None


def ratio(a, b):
    if a is None or not b:
        return None
    return a / b


def prepare_posts(posts):
    rows = []
    for p in posts or []:
        og = parse_og(p.get("og"))
        ins = p.get("insights") or {}
        row = {
            "url": p.get("url", ""),
            "type": p.get("type") or ("reel" if "/reel/" in p.get("url", "") else "post"),
            "views": num(p.get("views")) or num(ins.get("views")),
            "likes": num(p.get("likes")) if p.get("likes") is not None else og.get("likes"),
            "comments": num(p.get("comments")) if p.get("comments") is not None else og.get("comments"),
            "date": p.get("date") or og.get("date", ""),
            "caption": p.get("caption") or og.get("caption", ""),
        }
        row["hook"] = p.get("hook") or first_line(row["caption"])
        row["cta"] = p.get("cta") or detect_cta(row["caption"])
        if ins:
            reach = num(ins.get("reach"))
            row["insights"] = {
                "reach": reach,
                "non_follower_pct": num(ins.get("non_follower_pct")),
                "saves": num(ins.get("saves")),
                "shares": num(ins.get("shares")),
                "follows": num(ins.get("follows")),
                "saves_per_reach": ratio(num(ins.get("saves")), reach),
                "shares_per_reach": ratio(num(ins.get("shares")), reach),
                "follows_per_reach": ratio(num(ins.get("follows")), reach),
            }
        rows.append(row)
    return rows


def score_account(handle, followers, posts):
    med_views = median([p["views"] for p in posts])
    med_likes = median([p["likes"] for p in posts])
    for p in posts:
        if p["views"] and med_views:
            p["multiple"] = p["views"] / med_views
            p["basis"] = "views"
        elif p["likes"] and med_likes:
            p["multiple"] = p["likes"] / med_likes
            p["basis"] = "likes"
        else:
            p["multiple"] = None
            p["basis"] = ""
        inter = (p["likes"] or 0) + (p["comments"] or 0)
        p["eng_per_view"] = ratio(inter, p["views"]) if (p["likes"] is not None or p["comments"] is not None) else None
        p["comments_per_like"] = ratio(p["comments"], p["likes"])
        if not p["cta"] and (p["comments_per_like"] or 0) >= 0.5 and (p["comments"] or 0) >= 30:
            p["cta"] = "comment keyword (estimated)"
    posts.sort(key=lambda p: (p["multiple"] is not None, p["multiple"] or 0), reverse=True)
    fol = num(followers)
    return {
        "handle": handle,
        "followers": fol,
        "posts_read": len(posts),
        "median_views": med_views,
        "median_likes": med_likes,
        "views_per_follower": ratio(med_views, fol),
        "top_multiple": posts[0]["multiple"] if posts and posts[0]["multiple"] else None,
        "posts": posts,
    }


def fmt(n, pct=False, x=False):
    if n is None:
        return "n/a"
    if pct:
        return f"{n * 100:.1f}%"
    if x:
        return f"{n:.1f}×"
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 10_000:
        return f"{n / 1_000:.1f}K"
    return f"{n:,.0f}"


def short(text, n=70):
    text = (text or "").replace("|", "/").replace("\n", " ").strip()
    return text if len(text) <= n else text[: n - 1] + "…"


def analyze(data):
    acc = data.get("account") or {}
    me = score_account(acc.get("handle", ""), acc.get("followers"), prepare_posts(acc.get("posts")))
    comps = [score_account(c.get("handle", ""), c.get("followers"), prepare_posts(c.get("posts")))
             for c in data.get("competitors") or []]

    everything = []
    for a in [me] + comps:
        for p in a["posts"]:
            if p["multiple"] is not None:
                everything.append({**p, "handle": a["handle"]})
    everything.sort(key=lambda p: p["multiple"], reverse=True)
    third = max(1, len(everything) // 3)
    top, bottom = everything[:third], everything[-third:] if len(everything) >= 3 else []

    def share(group, pred):
        return ratio(sum(1 for p in group if pred(p)), len(group)) if group else None

    patterns = {
        "sample_posts": len(everything),
        "sample_accounts": 1 + len(comps),
        "keyword_cta_top": share(top, lambda p: p["cta"].startswith("comment keyword")),
        "keyword_cta_bottom": share(bottom, lambda p: p["cta"].startswith("comment keyword")),
        "hook_words_top": median([len(p["hook"].split()) for p in top if p["hook"]]),
        "hook_words_bottom": median([len(p["hook"].split()) for p in bottom if p["hook"]]),
        "reels_top": share(top, lambda p: p["type"] == "reel"),
    }
    hits = [p for p in everything if p["multiple"] >= 3]
    return {"account": me, "competitors": comps, "hits": hits, "patterns": patterns}


def to_markdown(r):
    me, comps = r["account"], r["competitors"]
    L = []
    L.append(f"# Numbers for @{me['handle']}\n")
    L.append("| Followers | Posts read | Median views | Median likes | Views per follower | Top multiple |")
    L.append("|---|---|---|---|---|---|")
    L.append(f"| {fmt(me['followers'])} | {me['posts_read']} | {fmt(me['median_views'])} | {fmt(me['median_likes'])} "
             f"| {fmt(me['views_per_follower'], x=True)} | {fmt(me['top_multiple'], x=True)} |\n")

    L.append("## Your posts ranked by outlier multiple\n")
    L.append("| Post | Type | Views | Likes | Comments | Multiple | Comments/like | Ask | Hook |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for p in me["posts"]:
        L.append(f"| {p['url']} | {p['type']} | {fmt(p['views'])} | {fmt(p['likes'])} | {fmt(p['comments'])} "
                 f"| {fmt(p['multiple'], x=True)} | {fmt(p['comments_per_like'], x=True)} | {short(p['cta'], 25)} | {short(p['hook'])} |")
    ins_rows = [p for p in me["posts"] if p.get("insights")]
    if ins_rows:
        L.append("\n### From insights\n")
        L.append("| Post | Reach | Non-followers | Saves/reach | Shares/reach | Follows/reach |")
        L.append("|---|---|---|---|---|---|")
        for p in ins_rows:
            i = p["insights"]
            nf = f"{i['non_follower_pct']:.1f}%" if i["non_follower_pct"] is not None else "n/a"
            L.append(f"| {p['url']} | {fmt(i['reach'])} | {nf} | {fmt(i['saves_per_reach'], pct=True)} "
                     f"| {fmt(i['shares_per_reach'], pct=True)} | {fmt(i['follows_per_reach'], pct=True)} |")

    if comps:
        L.append("\n## Competitors\n")
        L.append("| Account | Followers | Posts read | Median views | Median likes | Top multiple |")
        L.append("|---|---|---|---|---|---|")
        for c in sorted(comps, key=lambda c: c["top_multiple"] or 0, reverse=True):
            L.append(f"| @{c['handle']} | {fmt(c['followers'])} | {c['posts_read']} | {fmt(c['median_views'])} "
                     f"| {fmt(c['median_likes'])} | {fmt(c['top_multiple'], x=True)} |")

    L.append("\n## Posts that hit (multiple of 3 or more)\n")
    if r["hits"]:
        L.append("| Account | Post | Multiple | Views | Comments | Ask | Hook |")
        L.append("|---|---|---|---|---|---|---|")
        for p in r["hits"]:
            L.append(f"| @{p['handle']} | {p['url']} | {fmt(p['multiple'], x=True)} | {fmt(p['views'])} "
                     f"| {fmt(p['comments'])} | {short(p['cta'], 25)} | {short(p['hook'])} |")
    else:
        L.append("No post in the sample reached 3 times its account's median.")

    pt = r["patterns"]
    L.append("\n## Top vs bottom (top and bottom third by multiple)\n")
    L.append(f"- Sample: {pt['sample_posts']} posts from {pt['sample_accounts']} accounts.")
    L.append(f"- \"Comment a keyword\" ask in the top third: {fmt(pt['keyword_cta_top'], pct=True)}, in the bottom third: {fmt(pt['keyword_cta_bottom'], pct=True)}.")
    L.append(f"- Hook length (median words) in the top third: {fmt(pt['hook_words_top'])}, in the bottom third: {fmt(pt['hook_words_bottom'])}.")
    L.append(f"- Share of reels in the top third: {fmt(pt['reels_top'], pct=True)}.")
    if pt["sample_posts"] < 30:
        L.append("- Small sample (under 30 posts): treat the patterns as hypotheses.")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description="Numbers for an Instagram account and its competitors from a JSON file")
    ap.add_argument("data", help="the data file, or - to read from stdin")
    ap.add_argument("--json", action="store_true", help="print the results as JSON")
    args = ap.parse_args()
    raw = sys.stdin.read() if args.data == "-" else open(args.data, encoding="utf-8").read()
    result = analyze(json.loads(raw))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        sys.stdout.write(to_markdown(result))


if __name__ == "__main__":
    main()
