# Reading Instagram from the user's browser

Everything here is read-only. Tool names below are for Claude in Chrome. In the
built-in browser the same tools are named `mcp__Claude_Browser__*`.

## Before you start

- Open a new tab of your own (`tabs_create_mcp`) and close it at the end. Do
  not work in the user's tabs.
- If a login page appears: stop and ask the user to sign in themselves.
- Instagram's interface follows the user's language (Arabic, English, …).
  Numbers may appear as Arabic-Indic digits ("٤٠١") or with words ("12.3K",
  "12.3 ألف"). Copy them as they are; the script converts them.

## 1. The profile

Open `https://www.instagram.com/<handle>/`, wait 3 seconds, then take
`get_page_text` and a screenshot.

Record:

| Field | Where |
|---|---|
| Name field | The bold line under the handle (not the handle) |
| Posts, followers, following | The numbers row |
| Category | Grey line above the bio, e.g. "Digital creator" |
| Bio | The lines under the category, verbatim |
| Link | Under the bio |
| Highlights | The names under the circles |
| Verified | Blue check next to the handle |
| Story | Coloured ring around the profile photo |
| User's own account? | An "Edit profile" button is shown |

**Follower count:** take it from the rendered profile page, not from the
profile's `og:description`. In testing, the meta tag showed a stale number.

## 2. Post links and pinned posts

Run with `javascript_tool` on the profile page:

```js
[...new Set([...document.querySelectorAll('a[href*="/p/"],a[href*="/reel/"]')]
  .map(a => a.getAttribute('href')))]
```

The first items of the grid may be pinned. You can spot them by the pin icon at
the top of the cover in the screenshot. Scroll once or twice for more than 12.

## 3. Reels: views, likes, comments and caption in one step

Open `https://www.instagram.com/<handle>/reels/` and run this with
`javascript_tool`. It waits for the covers to load, reads the view count on each
cover, then fetches each reel's `og:description` with a short pause:

```js
let L = [];
for (let i = 0; i < 20 && !L.length; i++) {
  L = [...document.querySelectorAll('a[href*="/reel/"]')];
  if (!L.length) await new Promise(s => setTimeout(s, 500));
}
const rows = L.map(a => ({
  url: a.getAttribute('href').replace(/^\/[^/]+\/reel\//, '/reel/'),
  views: (a.innerText || '').trim()
})).slice(0, 12);
for (const r of rows) {
  try {
    const h = await (await fetch('https://www.instagram.com' + r.url, { credentials: 'include' })).text();
    const m = h.match(/<meta property="og:description" content="([^"]*)"/);
    const t = document.createElement('textarea');
    t.innerHTML = m ? m[1] : '';
    r.og = t.value.replace(/[‎‏]/g, '');
  } catch (e) { r.og = 'ERR'; }
  await new Promise(s => setTimeout(s, 1200));
}
rows.map(r => r.url.slice(6, 17) + '|' + r.views + '|' + r.og.slice(0, 95).replace(/\n/g, ' ')).join('\n')
```

**Important:** tool results get cut off when they are long. That is why the
last line returns one short line per reel (code, views, first 95 characters of
`og`). If you need a full caption, open that post on its own (section 6).

- `og` looks like `2,140 likes, 2,743 comments - user on November 10, 2026: "caption"`.
  With an Arabic interface `on` becomes `في`. The first number is likes, the
  second comments.
- A very new reel, or an account that hides likes, returns no numbers or only
  one. Write the missing one as "not available".
- With a right-to-left interface the grid runs right to left. Trust the link,
  not the position of the cover.
- The first reels may be pinned and old. Check the date.
- Copy each line into the data file as `views` and `og`; the script extracts
  the numbers and the caption.

## 4. Regular posts (photos and carousels)

Same code, run on the profile page, with `a[href*="/p/"]` instead of `/reel/`.
They have no view count on the cover, so the script compares them by likes.

## 5. Insights (the user's own account only)

If the account belongs to the user, open each of the top 3 and bottom 2 posts,
click "View insights", and take `get_page_text`. Record:

| Label | Field |
|---|---|
| Views | `views` |
| Accounts reached / Viewers | `reach` |
| Non-followers (%) | `non_follower_pct` |
| Likes | `likes` |
| Comments | `comments` |
| Saves | `saves` |
| Shares | `shares` |
| Follows | `follows` |

Also the Professional dashboard
(`https://www.instagram.com/accounts/insights/?timeframe=30`): views over the
last 30 days, non-follower share, profile visits and link taps. These can lag a
day or two behind the per-post numbers.

## 6. Comments

Open the post (`https://www.instagram.com/p/<code>/`) and take `get_page_text`.
It returns the caption and roughly the first 15 comments, followed by the like,
comment and share counts. Only expand "View replies" if you need to see the
account owner's reply (for example, an auto-reply).

## Limits to state in the report

- Saves, shares and watch time are not visible on competitor posts (shares are
  sometimes shown under the post).
- Instagram search results are personalised to the signed-in account, so the
  competitors you find are not the whole market.
- Numbers are a snapshot. A post that is one day old may still grow.
