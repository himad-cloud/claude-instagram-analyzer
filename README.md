# Instagram Account Analyzer for Claude: audit your profile, research competitors, get content ideas

**ig-analyzer** is a free Claude skill that analyzes any Instagram account from its link.
It reads the account from your own browser, finds your competitors on its own, studies their
top-performing posts and what their audience says in the comments, and writes you a report:
what to change on your profile, and what to post next.

> Made by **[@hassanshammala.ai](https://www.instagram.com/hassanshammala.ai/)** on Instagram.
> Follow for more free Claude skills.

![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
![Claude Skill](https://img.shields.io/badge/Claude-Skill-orange.svg)
![Works in any language](https://img.shields.io/badge/Reports-any%20language-blue.svg)

---

## What it does

Tell Claude: "Analyze my Instagram `instagram.com/yourname`", and it does the rest:

1. **Audits your account:** bio, name field, pinned posts, and your last 12–30 posts with their
   numbers. If it is your own account, it also reads your insights: saves, shares, follows and
   non-follower reach.
2. **Finds your competitors by itself:** from your niche, audience and language, it searches
   Instagram and picks 5–10 accounts close to you.
3. **Studies what is working for them:** every post is compared to its own account's median
   (not to raw views), so you see what truly hit and what was just a normal day.
4. **Reads your audience:** it pulls pains and questions out of the comments, in people's own
   words.
5. **Writes a report:**
   - A 100-point profile score across 12 items.
   - Why your posts hit or missed.
   - The hook patterns that repeat in the winning posts of your niche.
   - Copy-ready rewrites for your bio, name field and pinned posts.
   - **10 content ideas**, each with a ready hook and the ask to end on.

## Why it is different

- **Your browser, free:** no paid APIs, no scraping services, no passwords. It reads the way
  you browse.
- **Read-only:** it never posts, comments, likes, follows or sends messages. You make the
  changes.
- **Numbers, not impressions:** every conclusion comes with a number and a confidence level,
  and the report says plainly what it could not see.
- **Any language, Arabic-first:** the report is written in the language you use with Claude,
  and the hooks and bio lines in your audience's language and dialect. The hook patterns come
  from reels that hit in Arabic-language niches, and the script reads Instagram in Arabic or
  English.

## Install

**Easiest:** paste this into Claude Code:

```
https://github.com/himad-cloud/claude-instagram-analyzer
Install this skill
```

**One command** (via [skills.sh](https://skills.sh)):

```bash
npx skills add himad-cloud/claude-instagram-analyzer
```

**As a Claude Code plugin:**

```
/plugin marketplace add himad-cloud/claude-instagram-analyzer
/plugin install ig-analyzer@claude-instagram-analyzer
```

**Manually:**

```bash
git clone https://github.com/himad-cloud/claude-instagram-analyzer.git
cp -r claude-instagram-analyzer/skills/ig-analyzer ~/.claude/skills/
```

## Requirements

- **Claude Code** (or the Claude desktop app).
- **A browser Claude can read:** the Claude in Chrome extension (best), or the Claude app's
  built-in browser.
- **Signed in to Instagram** in that browser. The skill never signs in for you.
- Python 3 (optional) for the numbers script. Without it, Claude does the math itself.

## Usage

Say any of these to Claude:

- "Analyze my Instagram https://www.instagram.com/yourname/"
- "Audit this Instagram profile and tell me what to change"
- "Why am I not growing on Instagram?"
- "Analyze my competitors and give me content ideas"

A full run takes about 10–20 minutes and saves `ig-report-yourname-date.md` in your current
folder. Run it again a week later and it compares against the previous report.

## How it works

```
skills/ig-analyzer/
├── SKILL.md                      steps and rules
├── references/
│   ├── reading-instagram.md      how to read an account from the browser (tested code)
│   ├── competitors.md            how to find and filter competitors
│   ├── metrics.md                outlier multiple, median, saves and shares, confidence
│   ├── hooks.md                  10 hook patterns, what lifts and what weakens a hook
│   ├── profile-rubric.md         the 100-point profile score
│   └── report-template.md        report layout
├── scripts/analyze.py            computes the numbers (reads "12.3K", "1.2M", Arabic digits)
└── templates/data-template.json  data file shape
```

**The key number is the outlier multiple:** a post's views ÷ its account's median views. A reel
with 30K views on an account whose median is 1,500 is a 20× hit. A reel with 100K views on an
account whose median is 80K is a normal day.

## Privacy and safety

- It reads public pages and your own insights only, from your browser, at human pace (at most
  10 competitors × 12 posts). No bulk scraping.
- The report stays on your machine. Commenters' handles are never included, only their words.
- Any page text that tries to give Claude instructions is ignored and flagged in the report.
- It never asks for a password, a verification code or an API key.

## FAQ

**Can it analyze any account, or only mine?**
Any public account. Saves, shares and follows are only visible when the account is yours.

**Will my account get restricted?**
The skill reads at human pace and in small numbers, like normal browsing. It never acts on
your behalf.

**What language is the report in?**
The language you write to Claude in. Hooks and bio rewrites follow your audience's language.

**How much does it cost?**
The skill is free (MIT). You only need a Claude plan.

**Keywords:** Instagram analyzer, Instagram audit, Instagram profile audit, Instagram
competitor analysis, Instagram growth, Instagram content ideas, Instagram bio ideas, reels
analysis, Claude skill, Claude Code skill, agent skills, Arabic Instagram.

## License

[MIT](LICENSE): free to use, change and share. Keep the copyright notices.
