# RFS Discoverability: Descriptions, Topics, Previews & Distribution

How Real-Fruit-Snacks repositories get found on GitHub search, topic pages, link unfurls, and curated lists—without breaking the ultra-minimal README contract or the Plain / Specific / Dry / Honest voice.

## 1. What GitHub Actually Ranks

GitHub repository search weighs, roughly in order: **repository name → description → topics → README text**. Line count is not a factor; the words people type are. Google indexes the same fields plus the GitHub Pages site.

- **Name:** `thing-it-does`, lowercase, hyphenated (already enforced in `BRAND.md` §5).
- **Description:** the single most important sentence. It is also the link-unfurl text and the catalog one-liner.
- **Topics:** the only field that places a repo on a browsable **topic page** (`github.com/topics/<name>`).
- **README:** indexed full text. Category nouns and well-known alternatives here catch long-tail searches.

## 2. Description Formula (`≤ 60` chars, no trailing period)

Lead with **the job + the noun people search for**. Name the platform or product when it narrows the job.

| Weak | Strong | Why |
|---|---|---|
| `A grab-bag of my PowerShell scripts, each one standalone` | `PowerShell scripts that list, review and prune GitHub repos` | Names the job, not the shape of the repo |
| `Keeps a box's targets, notes, creds and tools in order` | `Keeps HackTheBox targets, notes, creds and tools in order` | `HackTheBox` is what people type |
| `Every tool I maintain, shown by its job: ...` (69 chars) | `Catalog of every RFS tool, shown by what goes in and out` | Fits the limit, leads with `Catalog` |

Keep the description **byte-identical** everywhere it appears (the `standard-readme` rule): README line 1, the package manifest `description` (`Cargo.toml`, `pyproject.toml`, `package.json`), the cover `description` in `docs/assets/cover.toml`, and every catalog surface (`tools.json`, `make-board.py`, the hub pages). `verify-brand.py --repo` warns on any drift.

## 3. Topic Formula (Tools `10–15`, Hubs `5–10`, GitHub max `20`)

Build topics from five buckets, reusing **existing popular slugs** (check `github.com/topics/<name>` or `github/explore`) rather than inventing new ones:

1. **Language** (`1`): `rust`, `go`, `python`, `csharp`, `typescript`, `powershell`.
2. **Platform** (`1–2`): `windows`, `linux`, `kali-linux`, `browser-extension`, `cli`, `desktop-app`.
3. **Domain / job** (`3–5`): what it does in searchable nouns (`screenshot`, `disk-usage`, `reverse-shell`, `mtls`).
4. **Ecosystem / audience** (`1–3`): `hackthebox`, `obsidian`, `qbittorrent`, `pentesting`, `red-team`.
5. **Alternative-to** (`0–3`, only when honest): `windirstat-alternative`, `sharex-alternative`.

Plus **`local-first` on every repository**, so GitHub's `local-first` topic page shows the whole catalog together. Never pair a curated topic with its own alias (`go` + `golang`); check aliases in `github/explore/topics/<name>/index.md`.

## 4. README Keyword Rule (Length Budget Unchanged: 40–60 Lines)

Do not pad READMEs for search. Instead, make sure the existing bullets contain:

- The **category noun** in plain words at least once (`screenshot tool`, `disk space analyzer`, `SSH server`).
- An optional **`Similar to:`** bullet naming well-known tools **only when the comparison is fair** (same job, same platform). Never claim feature parity you have not shipped.
- An **Issues link** in the Documentation list (where to ask questions and report bugs).
- **`## License` as the last section**, described in a sentence: `Free to use, modify, and share under the [MIT License](LICENSE).`

## 5. Pages SEO Contract (Google indexes project pages better than repo pages)

Every project page `<head>` carries:

| Tag | Rule |
|---|---|
| `<title>` | `<repo> — <description>` (hubs keep their brand title) |
| `<meta name="description">` | `<= 160` chars, starting with the description; general tools use 120–160 chars to add the category and platform |
| `<link rel="canonical">` | The page's own `https://real-fruit-snacks.github.io/<repo>/` URL |
| JSON-LD | One `SoftwareApplication` block between `<!-- rfs:jsonld -->` markers: `name`, `description`, `url`, `sameAs` (repo), `applicationCategory`, `operatingSystem`, `license`, free `offers`, `author` |

```html
<!-- rfs:jsonld -->
<script type="application/ld+json">
{"@context":"https://schema.org","@type":"SoftwareApplication","name":"<repo>","description":"<description>",
 "url":"https://real-fruit-snacks.github.io/<repo>/","sameAs":"https://github.com/Real-Fruit-Snacks/<repo>",
 "applicationCategory":"UtilitiesApplication","operatingSystem":"Windows","license":"https://opensource.org/licenses/MIT",
 "isAccessibleForFree":true,"offers":{"@type":"Offer","price":"0","priceCurrency":"USD"}}
</script>
<!-- /rfs:jsonld -->
```

Never invent ratings or reviews to chase rich results. Both domains publish a `robots.txt` that names one sitemap, `https://rfs.tools/sitemap.xml`. `scripts/catalog.mjs` in `rfs.tools` writes it from `tools.json`, project pages included, and CI checks it with `--check`. Submit it once in Google Search Console.

## 6. Social Preview (Manual, One Time Per Repo)

GitHub has **no API** for the social preview image. Upload `docs/assets/social-dark.png` (`1280×640`, generated by `tools/make-cover.py`) in **Settings → General → Social preview**. Hubs use `assets/og.png`. This image is what Discord, Slack, Reddit, X, and iMessage show when a repo link is shared; without it they show a generic GitHub card.

## 7. Distribution (Where New Traffic Actually Comes From)

Metadata helps people who are already searching. New visitors mostly arrive from posts and curated lists. Verified active lists that fit the catalog (read each list's `CONTRIBUTING` first; many expect some traction):

| List | Fits |
|---|---|
| `rust-unofficial/awesome-rust` | `screen-mark`, `port-sync`, `disk-sift`, `amazon-order-sync` |
| `avelino/awesome-go` | `shell-tunnel` |
| `enaqx/awesome-pentest`, `Hack-with-Github/Awesome-Hacking`, `infosecn1nja/Red-Teaming-Toolkit` | `pwn-*`, `cred-spray`, `hash-bait`, `ad-sweep`, `shell-tunnel` |
| `RunaCapital/awesome-oss-alternatives` | Weak fit (startup alternatives to commercial products) |

Avoid: archived lists (`janikvonrotz/awesome-powershell`), lists with paused PRs, and server-only lists (`awesome-selfhosted`) for desktop or CLI tools. Disclose authorship in every post (`Show HN`, `r/rust`, `r/netsec`).

## 8. Launch Checklist (General-Purpose Tools)

Adapted from `zenika-open-source/promote-open-source-project`. Security-testing repos are not launched through this checklist.

1. **Maturity gate:** a tagged release, working install line, live Pages demo, and no known data-loss bugs.
2. **Early users first:** ask people who actually use the tool for feedback (and a star if they like it) before any public post. Never trade stars.
3. **One post per platform:** Show HN, Lobsters, the single most relevant subreddit, and dev.to. Never repost the same tool to the same place.
4. **Timing:** Tuesday–Thursday morning US time; avoid holidays and weekends.
5. **Disclose authorship** in the first line, and stay in the thread for the first few hours to answer questions.
6. **Write one build article:** why it exists, one hard problem you solved, what it does not do yet. Link the repo, not a landing page.
7. **Keep users:** answer issues within a few days, label `good first issue` where there is a real one, ship regular releases with changelogs, and ask for feedback in the release notes.

**Show HN title format:** `Show HN: <repo> – <description>` (en dash, no exclamation points, no superlatives).

**Post outline (≤ 120 words):** what it does in one sentence → why you built it → what makes it different (local-first, no accounts) → install line → what feedback you want.

## 9. Sources & What We Adopted

| Source | Adopted | Rejected on purpose |
|---|---|---|
| `RichardLitt/standard-readme` | Description matches GitHub and the package manifest; License section last | Badges, Maintainers/Thanks sections, mandatory ToC |
| `ddbeck/readme-checklist` | Describe what it does, not what it is built from; say where to get help; describe the license | Author byline in every README |
| `zenika-open-source/promote-open-source-project` | Launch checklist (§8) | Contributor galleries, emoji, a chat server |
| `github/explore` | Topic aliases; plain style ("and" not "&", no exclamation points) | Self-promotional topic or collection pull requests |

## 10. Verify

```sh
# Offline brand checks (CI-safe)
python scripts/verify-brand.py --repo <path>

# Adds live GitHub metadata warnings: description length/sync, topic count,
# local-first, homepage, and custom social preview (needs an authenticated `gh`)
python scripts/verify-brand.py --repo <path> --github
```

`--github` only ever **warns**; it never fails a build, because it depends on network access and on settings that are changed by hand.
