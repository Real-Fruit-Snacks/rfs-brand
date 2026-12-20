---
name: rfs-brand
description: Apply the Real-Fruit-Snacks (RFS) brand to a repository, product or asset. Use for RFS branding, repository overhauls, rollouts, audits and continuing an existing review. Covers installed apps, CLIs, web UIs, GitHub Pages, icons, artwork, README, metadata and release verification.
license: MIT
metadata:
  author: Real-Fruit-Snacks
  version: "3.3.2"
  palette: Cyclorama Dawn — Steel & Beacon Orange
  manual: https://real-fruit-snacks.github.io/rfs-brand/
---

# RFS Brand Skill — Cyclorama Dawn (v3.3.2)

Self-contained agent skill for **Real-Fruit-Snacks** (**RFS**) — tagline **Built local-first.**  
World: **Cyclorama Dawn** · Palette: **Glacial Steel & Maritime Beacon Orange**  
Modes: **Beacon Horizon (`LX 263`, dark default)** · **Alabaster Day (`LX 512`, light opt-in)**

## Repository overhaul

For a complete refresh, follow [the repository checklist](references/repository-overhaul.md) from start to finish. A request to roll out RFS branding to a repo includes improving and testing the actual product every time. Include the site, docs, favicons and GitHub presentation. Keep explicitly narrow fixes narrow.

- Work on one named repo at a time. Resolve the skill folder from this file, then run `python scripts/overhaul.py --repo <checkout>` from that folder. Resume the saved review when asked to continue. Use `--new` to archive a finished run when starting a new overhaul.
- Review every path in the private `public-files.md`, including previously tracked files. Trace actual consumers, document keep or exclude decisions in `inventory.md` and keep personal instructions and review materials local. Preserve user files. Verify the proposed source, site and package contents independently before publication and check the public result afterward.
- Fix tracked `AGENTS.md` and `AGENTS.override.md` files during the review. Preserve each local copy, add ignore rules, remove only the Git entries with `git rm --cached -- <path>` and move useful contributor guidance into public docs. Repair links and verify the index, generated packages and published tree. A warning or a checklist entry alone does not resolve the issue.
- Apply the user's current authorization. Use `--scope publish` for an authorized source, metadata and Pages rollout, or `--scope release` when authorized to ship builds too. Follow project-specific branch and distribution rules. Start release planning before publishing changes that depend on the new version. Use `--github` to check identity and metadata before remote work. Verify the effective push credentials and browser account separately. All RFS writes must use the maintainer's Real-Fruit-Snacks account.
- Implement fixes as you go. Use `--record ID pass "observed result"`, `--record ID na "why absent"`, `--record ID blocked "what is missing"` or `--record ID open "what changed"`. Repeat the flag to batch results. Keep an inventory of actual controls, views and platforms alongside the report. Never infer visual or functional approval from the verifier alone.
- Continue through all independent work. Resolve ordinary decisions yourself. When an action needs the user, explain the specific blocker and group remaining questions. No repeated approval for an already authorized action. Never use another repository's approval.
- Run `--check` before final review, resolve remaining items, record J01 and J02, then rerun `--check`. It exits 1 for failures or an incomplete review. Report the achieved scope and evidence, with outstanding blockers or untested paths explicitly listed.

## Individual design and audit tasks

1. **Route & Choose Archetype:** Read only the reference doc(s) matching the task below. For web pages, pick 1 of the 5 bespoke archetypes in `references/page-archetypes.md` (never clone one template blindly) and start from `assets/starter-page.html` if creating a new page.
2. **Build with Cyclorama Dawn Primitives:** Load `rfs.css` -> `rfs-components.css` -> `rfs-motion.js` (or `rfs-tailwind.css` / `rfs-tokens.ts`). Use `--rfs-ease-detent` hardware controls, the 4 upgraded `<progress>` loaders, `D · Terminal Token` 4px badges, `.rfs-shell` scroll locks, branded `<dialog>` modals, and opt-in `.rfs-icon-live` part-level icon motion from `references/motion-and-icons.md`.
3. **Self-Critique & Run Bundled Auditor:** Reject AI-slop clichés (blue-slate darks, `in oklch` mud, Inter/Roboto CDN fonts, `99px` pill badges, fake macOS dots, raw `alert()`/`confirm()`, neon glows) and run the bundled standalone verifier before finishing:
   ```sh
   python scripts/verify-brand.py --repo <path-to-repo>
   ```
   Exit codes: `0` pass, `1` brand violation found, `2` invalid arguments. Add `--json` for machine-readable output.

## Non-Negotiable Invariants

- Keep shared controls and panels steady across tabs, Next, loading, copy feedback and errors. Measure position, size and corner radius before, during and after a switch at narrow widths and up to 200% text. Keep all content reachable.
- Inspect wildlife in every image, crop and animation. Check wing and body anatomy, spacing, natural motion and the full flight path at output size.

1. **Dark Default, Light Opt-In, Motion On:** Declare `<meta name="color-scheme" content="dark">` (`#050507`, neutral matte black with zero blue-slate tint) as explicit default; `#F5F7F9` (`LX 512`) is an opt-in user toggle. Keep CSS transitions, mechanical detents (`--rfs-ease-detent`), and View Transitions enabled by default while keeping SVG DOM static-first outside `@media (prefers-reduced-motion: no-preference)`.
2. **Two Chromatic Poles + Cartesian `in oklab` Only:** Glacial Steel (`#1F547A` / `#18496B` fill / `#74B8E8` dark ink / `#164669` light ink) and Maritime Beacon Orange (`#F06E2B` / `#FF9254` dark ink / `#AD3D0A` light ink). Always interpolate gradients with `in oklab` (`--rfs-horizon-gradient`, `--rfs-horizon-rule`)—never polar `in oklch`. Pair status colors with words: Mint `[ok]` (`#3DDC97` / `#127247`), Amber `[!]` (`#FFC247` / `#885800`), Signal Crimson `[x]` (`#FF5C6C` / `#B91C2E`, fill `#C92438` / `#B91C2E` with `#FFFFFF`).
3. **Self-Hosted Variable Typography (Zero External CDNs):** `Big Shoulders Stencil` (`700–900`, uppercase, `+0.055em`), `Albert Sans` (`400–700`, UI/prose), and `Azeret Mono` (`400–600`, code/CLI/slugs, `tabular-nums`).
4. **Hardware Chrome, Badges, Code & 60 Icons:**
   - `D · Terminal Token` badges only (`4px` radius, `--rfs-code-bg`, `1px` `--rfs-line`, colored `[tag]` `.k` + neutral label). Zero `99px` pills, status dots, or macOS traffic lights.
   - Wrapped `.rfs-code-card` blocks with explicit language header and `.rfs-tok-*` syntax roles (`.rfs-code-scroll` opt-in for ASCII art).
   - 60 Precision Silkscreen icons (`24×24`, `1.75px` `square`/`miter`, `>= 44×44px` tap targets, opt-in `.rfs-icon-live` + bespoke `part-*` motion verbs)—zero emoji or third-party rounded icon packs.
   - 4 upgraded loaders (`.rfs-progress-dmx-shell`, `.rfs-progress`, `.rfs-led-ladder`, `.rfs-progress-ring` with `background-image:` so `border-area` stays hollow).
5. **App-Shell Scrollbars & Zero Native Popups:** Isolate top headers in `.rfs-shell` -> `.rfs-shell-header` above `.rfs-scroll-region`. Strictly forbid `window.alert()`, `window.confirm()`, and `window.prompt()`; destructive actions MUST open `<dialog class="rfs-dialog is-destructive">` naming the target, `autofocus` on **Cancel**, and `.rfs-btn-fault` confirm.
6. **Product Icons, CAD Geometry (`[dwg] rfs-01`–`rfs-06`) & Minimal README:** Reserve the `RFS` monogram (`rfs-01`, Sunrise with segmented baseline) strictly for org hubs; every standalone app, web tool, tray utility, or extension MUST ship its own distinctive **Product Icon (`rfs-06`)** on the shared `64×64u rx 14` Cyclorama Dawn chassis (1 bold bespoke silhouette filling the centered `44×44u` slot, **omitting the bottom bar** so rising wash carries family DNA and `16px` favicons stay sharp)—never clone `[RFS] + <NAME>` in headers or favicons. Never stretch or hand-edit org marks (`14u` clear space; `400×64u` lockup collapses `< 160px`; `1200×560` / `1280×640` illustrated covers use `0.32` light wash). Keep `README.md` at 40–60 lines with a `<= 60`-char no-period summary and adaptive `<picture>` covers; put full docs in `docs/*.md` (never GitHub Wiki).

7. **Afterglow in products.** Use the landscape to introduce a product or illustrate its purpose. Keep file lists, controls and ordinary tasks on plain surfaces. Check the cropped subject and text in both themes. For motion, verify the start, middle and end, then interrupt and replay it. Use a still image when motion is reduced.

## Progressive Disclosure Routing

Read **only** the reference doc(s) matching the current task:

| Task | Read First | Bundled / Hosted Artifact |
|---|---|---|
| Full repository and product refresh or resuming a rollout | `references/repository-overhaul.md` | `scripts/overhaul.py` saves the per-checkout review and runs the verifier |
| Using Afterglow, composing a Photo cover, reviewing motion, or checking editor selections | `references/afterglow.md` | `assets/starter-page.html`, landscape stills and editor colors in the developer kit |
| Choosing a GitHub Pages or web app layout (preventing clones) | `references/page-archetypes.md` | 5 bespoke RFS archetypes + `assets/starter-page.html` |
| Building buttons, badges, controls, loaders, dialogs, toasts, charts | `references/web-ui-components.md` | `rfs.css`, `rfs-components.css`, `rfs-motion.js`, Tailwind v4, TS, DTCG |
| Using `--rfs-ease-detent`, 60 icon names & `part-*` verbs, Product Icons & CAD (`rfs-01`–`rfs-06`) | `references/motion-and-icons.md` | Full 60-icon verb table + Product Icon chassis + 6 CAD sheets (`rfs-01`–`rfs-06`) |
| Creating an app icon, favicons, touch/PWA icons, or a Windows `.ico` | `references/motion-and-icons.md` §5 | Bundled `scripts/make-app-icon.py` (one `64×64` SVG → full multi-surface kit) |
| Writing READMEs, CLI errors, microcopy, release notes, screenshots | `references/voice-and-docs.md` | 40–60 line `README.md` + `docs/*.md` + redaction rules |
| Writing repo descriptions, choosing topics, Pages head tags, social previews, launch posts, or listing a tool on awesome-lists | `references/discoverability.md` | Description + topic formulas, Pages SEO head contract, launch checklist, `verify-brand.py --github` metadata warnings |
| Building Rust, Go, Python, PowerShell, or C# CLIs / Windows apps | `references/cli-tui-native.md` | `NO_COLOR` CLI grammar, exit `0/1/2`, Win32 DWM |
| Reviewing or auditing any RFS repository before commit/release | `references/audit-rubric.md` | Bundled `scripts/verify-brand.py --repo <path>` |

## Bundled Product Icon & Favicon Generator

Design one bespoke `64×64` `[dwg] rfs-06` SVG (centered `44×44u` symbol, no bottom bar), then generate every surface from it—no `rfs-brand` clone required (needs `pip install resvg-py pillow`):

```sh
python scripts/make-app-icon.py --svg path/to/icon.svg --out docs/ [--favicon-pngs] [--desktop-ico assets/app.ico]
```

Writes `icon.svg`, `favicon.ico` (`16/32/48`), full-bleed `rx 0` `apple-touch-icon.png` (`180`), `icon-192.png`, `icon-512.png`, `icon-maskable-512.png` (`80%` safe circle), and optional Windows `.ico` (`16–256`). Refuses SVGs that clone the parent `RFS` monogram (exit `1`) unless `--allow-org-mark` is passed for org hubs.

## Standalone Asset Fetch (When `rfs-brand` Repo Is Not Cloned Locally)

```sh
curl -LO https://real-fruit-snacks.github.io/rfs-brand/assets/rfs.css
curl -LO https://real-fruit-snacks.github.io/rfs-brand/assets/rfs-components.css
curl -LO https://real-fruit-snacks.github.io/rfs-brand/assets/rfs-motion.js
curl -LO https://real-fruit-snacks.github.io/rfs-brand/assets/rfs-icons.svg
```

- **Full kit & generators:** `https://real-fruit-snacks.github.io/rfs-brand/llms.txt` · `tools/make-app-icon.py` (app icons & favicons) · `tools/make-cover.py` (covers) · `tools/make-tokens.py` (DTCG/Tailwind/TS) · `tools/make-icons.py` (60 icons).
