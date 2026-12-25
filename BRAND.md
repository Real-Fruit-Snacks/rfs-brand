# RFS Brand Guide

**Real-Fruit-Snacks** · short form **RFS** · tagline **Built local-first.**  
World: **Cyclorama Dawn** · Palette: **Steel & Beacon Orange**  
Modes: **Beacon Horizon (`LX 263`, dark default)** · **Alabaster Day (`LX 512`, light)**

This file is the source of truth. If an asset in `brand/` or `assets/` disagrees with `BRAND.md`, update the generator and regenerate.

---

## 1. Color — *Steel & Beacon Orange*

Two canonical modes built on a neutral matte cyclorama ground (**Blackout `#050507`**, explicit default on every RFS page via `<meta name="color-scheme" content="dark">`) and an opt-in **Alabaster Day (`#F5F7F9`)** daylight paper. Two calibrated chromatic poles — **Glacial Steel** and **Maritime Beacon Orange** — sweep across horizon washes, lighting rules, and focus states. Every text pairing passes WCAG AA (≥ 4.5:1) and every interactive control border passes WCAG 1.4.11 (≥ 3:1).

| Token | Dark (`LX 263`) | Light (`LX 512`) | Role |
|---|---|---|---|
| `bg` | `#050507` | `#F5F7F9` | Page ground. Neutral matte cyclorama black (zero blue-slate drift) or alabaster paper. |
| `rail` | `#070709` | `#EAEEF2` | Navigation rail and secondary structural chrome. |
| `surface` | `#0C0C10` | `#FFFFFF` | Cards, panels, proof desk, and terminal frames. |
| `raised` | `#14141A` | `#E3E8EE` | Inputs, chips, pills, and nested elements. |
| `line` | `rgba(255,255,255,0.14)` (`#27272E`) | `rgba(13,16,22,0.16)` (`#CFD5DC`) | Hairlines and structural dividers. |
| `line-strong` | `#62646D` | `#6E7682` | Control borders (≥ 3.1:1 against `bg`, `surface`, `raised`, and `code-bg`). |
| `text` | `#F4F5F8` | `#0D1016` | Primary copy and headlines. |
| `mute` | `#B3B5C0` | `#474D59` | Secondary copy, metadata and captions. Contrast on raised surfaces is 8.99:1 in dark and 6.89:1 in light. |
| `steel` | `#1F547A` | `#1F547A` | Glacial Steel physical cyclorama wash pole. |
| `steel-fill` | `#18496B` | `#18496B` | Primary Steel fill (`#FFFFFF` text ≥ 9.5:1). |
| `steel-ink` | `#74B8E8` | `#164669` | Text-safe Glacial Steel for labels, counts, and cue indices. |
| `beacon` | `#F06E2B` | `#F06E2B` | Maritime Beacon Orange physical cyclorama wash pole (`#CC5016` deep wash). |
| `beacon-ink` | `#FF9254` | `#AD3D0A` | Text-safe Maritime Beacon Orange for links, active indicators, and focus rings. |
| `primary` | `#F06E2B` | `#AD3D0A` | Single-color brand accent (dark graphic/beacon; light accessible ink/fill). |
| `on-primary` | `#050507` | `#FFFFFF` | Text and icons on solid `primary` fills. Contrast is 6.76:1 in dark and 6.09:1 in light. |
| `accent` · Amber | `#FFC247` | `#885800` | Terminal warnings (`!`), highlights, secondary tags. |
| `signal` · Mint | `#3DDC97` | `#127247` | Terminal success (`ok`). Only ever means "succeeded". |
| `fault` · Signal Crimson | `#FF5C6C` | `#B91C2E` | Error/failure ink (`x`), borders, `[fail]` tags, diff deletions. Distinct from Beacon Orange (`26°` separation). |
| `fault-fill` | `#C92438` | `#B91C2E` | Destructive button fill. White text has 5.54:1 contrast in dark and 6.43:1 in light. Hover uses `#E02E44` and `#991525`. |
| `code-bg` | `#08080B` | `#EEF2F5` | Terminal and code block surface. |
| `selection` | `#74B8E8` | `#164669` | Solid selection fill on a web page. |
| `on-selection` | `#050507` | `#FFFFFF` | Selected web text. Use the system pair in forced colors. |

Machine-readable tokens, framework bridges & agent skill: [`brand/tokens/rfs.css`](brand/tokens/rfs.css), [`brand/tokens/rfs-components.css`](brand/tokens/rfs-components.css), [`brand/tokens/rfs.tokens.json`](brand/tokens/rfs.tokens.json), [`brand/tokens/rfs.dtcg.json`](brand/tokens/rfs.dtcg.json) (W3C DTCG), [`brand/tokens/rfs-tailwind.css`](brand/tokens/rfs-tailwind.css) (Tailwind v4 `@theme`), [`brand/tokens/rfs-tokens.ts`](brand/tokens/rfs-tokens.ts), [`brand/BRAND-RULES.md`](brand/BRAND-RULES.md), and [`skills/rfs-brand/SKILL.md`](skills/rfs-brand/SKILL.md).

### Editor colors

For code editors, preserve syntax colors by tuning the fills beneath them. Use the caret for focus, frame the active search result in amber and retain signs alongside diff colors. Check changed words over changed lines and matches over the current line. The [editor examples](docs/index.html#editor-colors) show the lowest text ratio across 31 named styles in each palette.

The [VS Code overrides](brand/tokens/rfs-editor.json) apply to Cyclorama Dawn, Steel and Day. [Merge the settings](docs/USAGE.md#editor-colors) into your editor, keeping local preferences intact.

### Six-Phase Cyclorama Scale (`LX 001` – `LX 512`)

Full web surfaces (`real-fruit-snacks.github.io`) support six lighting cues driven by a horizontal cyclorama crossfade:

- `LX 001` **Blackout** (dark) — `#06070A` → `#090B10` → `#131922`
- `LX 127` **Glacial Steel** (dark) — `#070A0E` → `#133954` → `#1F547A`
- `LX 263` **Beacon Horizon** (dark default) — `#07090D` → `#1E5078` → `#F06E2B`
- `LX 389` **Maritime Flame** (dark) — `#0B0707` → `#7A2A0A` → `#CC5016`
- `LX 455` **Warm Frost** (light) — `#FDF8F5` → `#F0E6DE` → `#DCE5ED`
- `LX 512` **Alabaster Day** (light default) — `#F5F7F9` → `#F0F4F8` → `#FDF5F0`

### Color Rules

- **Status always carries words.** Mint (`ok`), Amber (`warn`), and Signal Crimson (`fail`) never stand alone without explicit text (WCAG 1.4.1).
- **Focus indicator:** 2px solid `focus` (`#FF9254` dark / `#AD3D0A` light) with 3px `outline-offset` on `:focus-visible`.
- **Horizon wash, never neon glow.** Use clean multi-stop linear washes sweeping Steel (`#18496B` / `#1F547A`) into Beacon Orange (`#CC5016` / `#F06E2B`). Do not add radial neon halos or blue-tinted drop shadows on cards.
- **Forced Colors Mode:** Always provide `@media (forced-colors: active)` system color fallbacks (`Canvas`, `CanvasText`, `Highlight`, `LinkText`, `GrayText`).

---

## 2. Typography

Three self-hosted variable SIL OFL families (zero external CDN calls):

- **Display / Wordmark / Headlines:** **Big Shoulders Stencil** (`700–900`, uppercase condensed theatrical stencil, tracking `+0.055em`)
- **UI & Prose:** **Albert Sans** (`400–700`)
- **Code, Repo Slugs & Telemetry:** **Azeret Mono** (`400–600`)

```css
--rfs-font-display: "Big Shoulders Stencil", "Arial Narrow", sans-serif;
--rfs-font-sans: "Albert Sans", system-ui, -apple-system, sans-serif;
--rfs-font-mono: "Azeret Mono", ui-monospace, "Cascadia Code", Consolas, monospace;
```

| Role | Size / Line | Family · Weight | Tracking |
|---|---|---|---|
| Display | `clamp(2.55rem, 1.4rem + 3.4vw, 4.95rem)` / `0.96` | Big Shoulders Stencil 800 | `+0.055em` |
| Headline | `clamp(2rem, 1.4rem + 2vw, 3.15rem)` / `1.0` | Big Shoulders Stencil 700 | `+0.055em` |
| Title | `1.65rem` / `1.05` | Big Shoulders Stencil 700 | `+0.055em` |
| Body | `1rem` / `1.55` | Albert Sans 400 | `0` |
| Small | `0.875rem` / `1.5` | Albert Sans 400 | `0` |
| Label | `0.78rem` / `1.2` | Albert Sans 600 · uppercase | `+0.08em` |
| Code | `0.84rem` / `1.6` | Azeret Mono 400 | `0` |

**Space:** 4px grid (`--rfs-space-1` through `--rfs-space-9`: 4, 8, 12, 16, 24, 32, 48, 64, 96px).

---

## 3. Sunrise, the RFS mark

Use Sunrise for the organization and its hubs. The Sunrise tile takes the sun and valley from Afterglow. Its orange reflection runs through the center of the segmented baseline under the RFS letters. Keep them together and scale the artwork proportionally.

- **Tile** — `rfs-mark-dark.svg` and `rfs-mark-light.svg` use a 64 × 64 unit canvas with a 14 unit corner radius. Leave 14 units clear on each side.
- **Square** — Use `rfs-mark-*-square.svg` on home screens that supply their own corner shape.
- **GitHub profile** — Upload the [512 px Afterglow portrait](brand/social/rfs-avatar-dark-512.png) as a full square. GitHub supplies the circular crop. The landscape sits above the Sunrise letters and full segmented bar. Use the same file on light and dark backgrounds.
- **Favicon** — At 16–48 px, use `rfs-mark-small-*.svg`. The sun, two ridges and reflection fill a 16 px grid. Omit the initials at this size.
- **One color** — Use `rfs-mark-mono-white.svg` on dark backgrounds and `rfs-mark-mono-ink.svg` on light ones. Both have transparent backgrounds.
- **Lockups** — The horizontal drawing measures 400 × 64 units and the stacked drawing measures 300 × 180. Both pair the tile with the outlined Real-Fruit-Snacks name in Big Shoulders Stencil. Leave a quarter of the total height clear on each side. Below 160 px wide, use the tile.

Edit the drawings in `tools/make-identity.py` and run `python tools/make-marks.py`. The [logo preview](docs/index.html#mark), [download set](https://real-fruit-snacks.github.io/rfs-brand/assets/identity/rfs-sunrise.zip) and existing asset URLs use the same source.

### Product Icons, Favicons & App Marks (`[dwg] rfs-06` — Own Your App Icon)

Reserve the parent **`RFS` Monogram Tile (`[dwg] rfs-01`)** strictly for organization-level hubs (`Real-Fruit-Snacks`, `real-fruit-snacks.github.io`, `rfs.tools`, `rfs-brand`, `rfs-themes`). Every standalone application, web tool, desktop tray utility, CLI docs site, or browser extension **must design its own distinctive Product / Application Icon—and derive its favicons from that same mark**. Never reuse the `RFS` monogram as a generic prefix next to `<APP-NAME>` (e.g., `[RFS] OPEN-FILE` or `[RFS] SCREEN-MARK`), which makes browser tabs, taskbar pins, and tray icons indistinguishable.

- **Product tile** uses a 64-unit square with a 14-unit corner radius, a 1.25-unit rim and a subtle steel wash over `#050507` or `#FFFFFF`. Center a distinctive silhouette in the 44-unit slot, use steel facets and one Beacon detail, and omit the organization bar. Check the 16 px version and the circular mask. Compare the [product drawings](docs/index.html#app-icons) in both themes.
- **Full Centered Symbol Zone (`44×44u`, `x 10..54`, `y 10..54`):** Place **one bold, concrete product silhouette** or 2–3 crisp `square`/`miter` geometric primitives centered in `#F5F7F9` (dark) / `#0D1823` (light), optionally accented with Steel or Beacon (e.g., `open-file`'s chess rook, `screen-mark`'s capture brackets + diagonal Beacon arrow, `port-sync`'s opposing sync arrows). Never cram full repo names, multi-word text, or miniature UI screenshots inside a `64×64u` tile—every product icon must read unmistakably at **`16×16px`** browser-tab scale.
- **App Header Composition:** Pair `[Product Tile] + APP-NAME` in the app header (marking the icon `aria-hidden="true"` or `alt=""` when adjacent to visible text); keep `Real-Fruit-Snacks` attribution quietly in the footer, eyebrow, or link metadata rather than prefixing the header with `[RFS]`.
- **Favicons & Multi-Surface Export Kit (`tools/make-app-icon.py`):** Derive every browser tab, bookmark, home-screen, PWA, and desktop surface from the same single `64×64` `icon.svg` master via `python tools/make-app-icon.py --svg icon.svg --out docs/`:
  - `icon.svg` (scalable `rx 14` master for modern SVG favicons & `<header>` marks)
  - `favicon.ico` (multi-res `16 / 32 / 48px` fallback; optional `favicon-{16,32,48}.png`)
  - `apple-touch-icon.png` (`180×180` **full-bleed square `rx 0`**, no outer hairline so iOS squircle masks show zero corner seams)
  - `icon-192.png`, `icon-512.png`, and `icon-maskable-512.png` (`512×512` full-bleed `rx 0` with foreground scaled inside the `80%` / `Ø 51.2u` safe circle)
  - Windows desktop/tray `app.ico` (`16..256px`, `--desktop-ico`) and extension PNGs (`--extra-png`).
  - Minimal canonical `<head>` tags: `<link rel="icon" href="favicon.ico" sizes="32x32">`, `<link rel="icon" href="icon.svg" type="image/svg+xml">`, `<link rel="apple-touch-icon" href="apple-touch-icon.png">`, and `<link rel="manifest" href="manifest.webmanifest">`.

---

## 4. Principles & Voice

Four core commitments held across every active public Real-Fruit-Snacks repository:

1. **01 / LOCAL — Local-first by default:** Software runs on your machine against your own files, certs, and processes—not behind a cloud sync service.
2. **02 / PRIVACY — No accounts or tracking:** Zero signups, zero telemetry beacons, and zero third-party analytics scripts.
3. **03 / OPEN — Source-first on GitHub:** Every active project is public, inspectable, and documented plainly alongside its inputs and outputs.
4. **04 / DIRECT — Direct downloads & reproducible setups:** Releases, source builds, and scripted setups stay straightforward and reproducible without extra lock-in.

Voice: **Plain**, **Specific**, **Dry**, **Honest**. No emoji, no hype words ("blazing", "seamless", "powerful", "supercharge"), no exclamation marks in headlines or README one-liners.

---

## 5. Naming

| Thing | Rule | Example |
|---|---|---|
| Repo | `thing-it-does`, lowercase, hyphens, 2–3 words | `port-sync` |
| Description | ≤ 60 chars, sentence case, no trailing period, matches README line 1; lead with the job + the noun people search for | `Keeps qBittorrent's port synced to Proton VPN` |
| Topics | Tools 10–15, hubs 5–10 (GitHub max 20): 1 language + 1–2 platform + 3–5 domain + ecosystem/audience + honest `<tool>-alternative`; `local-first` on every repo | `rust` `windows` `qbittorrent` `protonvpn` `port-forwarding` `local-first` |
| Social preview | Upload `docs/assets/social-dark.png` (hubs: `assets/og.png`) in Settings → Social preview; GitHub has no API for it | `social-dark.png` |
| CLI | One binary per repo, named after the repo | `port-sync` |
| Releases | SemVer `vX.Y.Z`, release title equals tag, no codenames | `v1.4.0` |
| Retiring | Archive on GitHub, mark read-only, move into `retired` in `tools.json` | `archive-example` |
| Deep docs | Versioned Markdown in `docs/*.md` (keep `README.md` 40–60 lines) | `docs/USAGE.md` |
| Account / Org | `Real-Fruit-Snacks` in URLs; **RFS** in marks and compact badges | `Real-Fruit-Snacks` |

---

## 6. Where Each Asset Goes — Static vs. Animated Standards

### Afterglow

The [dark](assets/rfs-horizon-dark.svg) and [light](assets/rfs-horizon-light.svg) illustrations show a striped sun above six steel ridges. Its reflection opens into a wider band of light at the bottom of the lake.

- **First introductions.** Put Real-Fruit-Snacks in full on banners and social cards. Set the name on the clear side of the image and leave the sun and the reflection unobstructed.
- **Crops.** Place the sun about three quarters of the way across wide banners. Center it on narrow covers. Keep the sun circular and its reflection directly below. On phones, place the view beneath the text.
- **Small sizes.** Use the [Afterglow profile picture](docs/index.html#profile-picture) for the Real-Fruit-Snacks account, brand manual header and handbook cover. Use the Sunrise tile for other compact organization marks and the letterless valley in RFS browser tabs. Each app gets its own symbol.
- **Interfaces.** Save the full scene for lead images. Use steel for structure and orange for the main action. Leave reading areas, tables and form controls on plain surfaces.
- **Motion.** Start with a still. For the optional ambient view, move the sunlight, birds and ripples while the ridges stay fixed.

### Photographic compositions

[Try the three directions](docs/index.html#composition). These images use generated landscapes and simulated light. Keep the vector artwork for identity and scalable graphics. Use a single image to introduce a project. Let the interface take over as soon as work starts.

| Direction | Subject | Where to use it |
| --- | --- | --- |
| Dawn | Afterglow or First Light, low sun and a warm reflection | Flagship covers and introductions |
| Steel | Stillwater, First Snow or Totality, cool ridges and a small point of light | Developer tools and quiet welcome screens |
| Day | Alpine Day, bright snow and a clear sky | Guides and light artwork |

These directions describe artwork. Keep the selected UI theme independent. Reserve encounters, lightning and the aurora for editorial features and optional wallpapers. Keep their colors out of status indicators.

For a wide introduction, give the left 40% to type and place the reflection near the right third. Center the valley in a square layout and put the title above the bright sky. On a phone, move type onto a solid panel above the picture. Get the crop right before adding shade. Check the complete label area at its final size using its actual foreground, including muted text. Use a solid backing if shading would obscure the scene.

### Motion and placement

Every animated SVG starts with a complete still frame. Apply animation only inside `@media (prefers-reduced-motion: no-preference)`. Static rasterizers, social previews, and reduced-motion viewers see the finished artwork.

| Standard | Canonical Files | Motion Budget & Loop | Technical Rules | Allowed Surfaces |
|---|---|---|---|---|
| **Static Standard** | `rfs-banner-{dark,light}.svg`, `rfs-banner-*-1600.png`, `rfs-social-org-*-1280x640.png`, `rfs-header-*-1500x500.png`, `rfs-avatar-*-1024.png`, `brand/mark/*` | **0ms / None** (zero `<style>` keyframes) | Outlined `<path>` glyphs only; full legibility at `400px` thumbnail width; deterministic `resvg` PNG export | Open Graph previews, social headers, profile avatars, print/stickers, link cards, reduced-motion fallbacks |
| **Animated One-Shot** | `assets/rfs-banner-{dark,light}-animated.svg`, `<repo>/docs/assets/cover-{dark,light}.svg` | **≤ 1.4s** banners (`1.22s` sunrise and rule sweep), **≤ 3.5s** typed covers; **plays once** (`fill-mode: both`, zero infinite loop) | Pure inline CSS `@keyframes` inside `@media (prefers-reduced-motion: no-preference)`; compositor `transform` / `opacity`; zero JS or SMIL (GitHub `camo` safe) | Org & repo README heroes, live documentation headers |
| **Afterglow** | `docs/assets/afterglow-{dark,light}.svg` | 18-second loop | Start with the PNG. Offer playback controls and honor reduced motion. |

| Need | File | Generator |
|---|---|---|
| GitHub profile picture (static, one image for both themes) | [Afterglow SVG](brand/social/rfs-avatar-dark.svg) and 256, 512 and 1024 px PNGs in `brand/social/` | `tools/make-avatar.py` |
| Favicons & PWA web icons (org hubs, static) | `brand/web/*` (`icon.svg`, `favicon.ico`, `apple-touch-icon.png`, `icon-192/512/maskable-512.png`, `manifest.webmanifest`, `head.html`) | `tools/make-marks.py` |
| Standalone app icons & favicons (`[dwg] rfs-06`) | `<repo>/docs/{icon.svg,favicon.ico,apple-touch-icon.png,icon-192/512/maskable-512.png}`, desktop `app.ico` | `tools/make-app-icon.py` |
| Brand marks & lockups (static) | `brand/mark/*`, `brand/lockup/*`, `assets/rfs-mark-*.svg` | `tools/make-marks.py` |
| Precision silkscreen icon library (60 SVGs + sprite) | `brand/icons/*.svg`, `brand/icons/rfs-icons.svg`, `brand/icons/icons.json` | `tools/make-icons.py` |
| Landscape without lettering (`1000×600`) | `assets/rfs-horizon-{dark,light}.svg` | `tools/make-org-art.py` |
| Org banner — Static (`1200×400` / `1600×533`) | `assets/rfs-banner-{dark,light}.svg`, `brand/lockup/rfs-banner-*-1600.png` | `tools/make-org-art.py` |
| Org banner — Animated One-Shot (`1200×400`) | `assets/rfs-banner-{dark,light}-animated.svg` | `tools/make-org-art.py` |
| Org social preview (static `1280×640`) | `brand/social/rfs-social-org-{dark,light}-1280x640.png` | `tools/make-org-art.py` |
| Social header (static `1500×500`) | `brand/social/rfs-header-{dark,light}-1500x500.png` | `tools/make-org-art.py` |
| Afterglow landscape | `docs/assets/afterglow-{dark,light}.svg` | `tools/make-afterglow.py` |
| Per-repo README cover (one-shot SVG) & social PNG | `<repo>/docs/assets/cover-{dark,light}.{svg,png}`, `social-{dark,light}.png` | `tools/make-cover.py` |
| CSS tokens, component kit & JSON | `brand/tokens/rfs.css`, `brand/tokens/rfs-components.css`, `brand/tokens/rfs.tokens.json` | Hand-maintained source |
| W3C DTCG, Tailwind v4 & TS token exports | `brand/tokens/rfs.dtcg.json`, `brand/tokens/rfs-tailwind.css`, `brand/tokens/rfs-tokens.ts` | `tools/make-tokens.py` |
| Installable agent skill & `llms.txt` | `skills/rfs-brand/SKILL.md`, `skills/rfs-brand/references/*.md`, `docs/llms.txt`, `brand/BRAND-RULES.md` | Hand-maintained source |

---

## 7. Repo Covers

Every active tool repository generates its README cover (`1200×560`, 12px radius) and GitHub social preview (`1280×640`, square) from one `docs/assets/cover.toml` via `tools/make-cover.py`:

- Place the Real-Fruit-Snacks signature above the name. Set the name in Big Shoulders Stencil, the summary in Albert Sans and the signature in Azeret Mono. On the README, the left column starts at 72 px and spans 480 px.
- Flow shows the input, operation and result. Terminal places a short transcript below the horizon. Orbit and Contour adapt the Afterglow landscape for related tools and data projects. These designs load the adjacent make-afterglow.py generator.
- Photo embeds a local still in the SVG. Choose `light = "dawn"` for Afterglow, `"steel"` for Stillwater or `"day"` for Alpine Day in a `[panel]` with `kind = "photo"`. Keep the flock, main light and reflection clear. Preview both themes and keep the still PNG available.
- For the Flow, Terminal, Orbit, Contour and Photo social previews, use a 630 px column starting 64 px from the left. Reserve the lower band for the Flow or Terminal example. Check the result at 335 and 400 px.
- Use an art panel with bleed enabled for a panoramic landscape. Supplied screenshots and framed drawings fit a 528 × 448 px area. For these layouts the social image adds 40 px around the README frame.
- **Zero font dependency:** Every glyph is converted to SVG `<path>` outlines via `fontTools`.

---

## 8. Motion

### What to watch

Use the [film studies](https://real-fruit-snacks.github.io/rfs-brand/#film-studies) to check a movement before choosing a duration. The films are slowed down for inspection with the 0.5× control. Keep interface responses short.

- **Trajectory · Totality.** The Moon enters and leaves on one diagonal. A drawer follows one axis in both directions. If someone changes direction, resume from the visible position.
- **Depth · Stormfront.** Clouds cross in front of the ridge while the rock stays fixed. Anchor the workspace and move the panel and its shadow together. Leave the text underneath still.
- **Cause and effect · Skyfall.** The impact comes before the wave reaches shore. A press should answer immediately, progress should follow actual work, and a success message should wait for the result.

Inspect the first, middle and final frames at actual size. Interrupt and reverse the action with both keyboard and pointer. On loops compare the last frame with the first, including reflections and shadows. Try reduced motion and check the result without animation. Films open on stills, play only on request and pause when out of view. Label lightning or flashes before playback. Keep the manual silent.

### Timing

- **Curves:**
  - `--rfs-ease: cubic-bezier(0.16, 1, 0.3, 1)` — **Expo Out** (primary entrances, DMX fader lifts, rule draws).
  - `--rfs-ease-in-out: cubic-bezier(0.65, 0, 0.35, 1)` — **Console Crossfade** (cyclorama washes, symmetric state swaps).
  - `--rfs-ease-exit: cubic-bezier(0.7, 0, 0.84, 0)` — **Crisp Exit** (dismissals, closing overlays, fading notices).
  - `--rfs-ease-linear: linear` — **Dwell / Telemetry** (constant-rate progress sweeps).
- **Durations:** `--rfs-dur-fast: 150ms`, `--rfs-dur-base: 250ms`, `--rfs-dur-slow: 520ms`, `--rfs-type-rate: 45ms`.
- **Rules:**
  - **Enabled by Default on Web UIs:** Browser animations, transitions, and circular View Transitions stay **enabled by default** across all RFS pages (never silently turned off by default). Still keep the un-animated base DOM complete so static rasterizers and instant-fallback environments always show finished content (never stranded at `opacity: 0`).
  - **One-shot vs. Ambient:** Banners (`≤ 1.4s`) and repo covers (`≤ 3.5s`) play once and lock onto the static frame. Afterglow uses an 18-second loop. Show the still by default and provide keyboard-accessible play and stop controls.
  - **Safety:** Compositor-only (`transform`, `opacity`), strictly `≤ 3` flashes/sec (target `0`, WCAG 2.3.1), zero JS or SMIL in SVG assets.

---

## 9. Terminal & Code

**Code blocks always display a language header + syntax coloring and wrap by default.** Wrap every framed multi-line snippet in `.rfs-code-card` with a `.rfs-code-head` language badge (`[rust]`, `[python]`, `[toml]`, `[css]`, `[shell]`) and syntax highlighting via `.rfs-tok-*` (`--rfs-syn-*`). Every `<pre>`, command row, and terminal block automatically inherits `white-space: pre-wrap; overflow-wrap: anywhere; word-break: normal; tab-size: 2` from `brand/tokens/rfs.css` so long commands, flags, and URLs remain readable without horizontal scrollbars at any viewport width (WCAG 1.4.10 Reflow). Reserve horizontal scrolling strictly as an opt-in via `.rfs-code-scroll` (or `[data-code-scroll]`) for column-aligned logs or ASCII diagrams.

| Prefix in `cover.toml` | Token | Dark | Light | Meaning |
|---|---|---|---|---|
| `$ ` | `beacon-ink` + `text` | `#FF9254` / `#F4F5F8` | `#AD3D0A` / `#0D1016` | Shell prompt and command |
| `ok ` | `signal` (Mint) | `#3DDC97` | `#127247` | Success (pair with a word stating what succeeded) |
| `! ` | `accent` (Amber) | `#FFC247` | `#885800` | Warning |
| `x ` | `fault` (Signal Crimson) | `#FF5C6C` | `#B91C2E` | Failure |
| *(none)* | `mute` | `#B3B5C0` | `#474D59` | Standard output |

---

## 10. Iconography, Syntax Highlighting & Diagrams

- **Precision Silkscreen Icons (`.rfs-icon`, 60-Icon Colorable Library):** Generated deterministically by `tools/make-icons.py` into `brand/icons/<name>.svg`, `brand/icons/rfs-icons.svg` (`<symbol id="rfs-i-<name>">` + `#rfs-icon-grad-horizon`), and `brand/icons/icons.json`. Vector stroke SVGs on a strict `24×24` optical grid (`2px` inset): `fill="none"`, `stroke="currentColor"`, `stroke-width="1.75"`, crisp industrial `stroke-linecap="square"` and `stroke-linejoin="miter"`. Standard sizes: `16px` (`.rfs-icon-sm`), `20px` (`.rfs-icon`), `24px` (`.rfs-icon-lg`), and `32px` (`.rfs-icon-xl`). Recolor cleanly using semantic classes `.rfs-icon-{text,mute,steel,beacon,ok,warn,fail}` or the Steel→Beacon gradient `.rfs-icon-horizon`. Organized into 6 categories (UI & Navigation, Actions & Controls, Files & Code, Security & System, Network/Media & Tools, Status/Theme & Time). Never use emoji or third-party rounded icon packs in UI, READMEs, or CLI output.
- **Code Syntax Highlighting:** Derived directly from the WCAG-calibrated semantic inks in `brand/tokens/rfs.css` so dark (`LX 263`) and light (`LX 512`) code blocks stay consistent with zero third-party themes:
  - `--rfs-syn-kw` (`.rfs-tok-kw`): `steel-ink` — keywords, types, storage modifiers (`fn`, `pub`, `const`)
  - `--rfs-syn-fn` (`.rfs-tok-fn`): `beacon-ink` — functions, commands, macros (`sync_port`, `println!`)
  - `--rfs-syn-str` (`.rfs-tok-str`): `accent` (Amber) — string literals, paths, URLs
  - `--rfs-syn-num` (`.rfs-tok-num`): `signal` (Mint) — numbers, ports, booleans
  - `--rfs-syn-com` (`.rfs-tok-com`): `mute` — comments and annotations
  - `--rfs-syn-add` / `--rfs-syn-del`: `signal` (`+`) / `fault` (`-`) — unified diff additions and deletions
- **Diagrams and Mermaid** use the `base` theme with `bg` behind `surface` nodes and `text` for Albert Sans labels. Use 2 px outlines in `steel-ink` for inputs, `beacon-ink` for actions and `signal` for results. Connect nodes with 2 px `steel-ink` arrows. Stack the flow on small screens and keep the labels at 1 rem. The [Mermaid example](docs/index.html#syntax) supplies the colors for each theme.

---

## 11. CLI & Terminal Output Standard

Every Real-Fruit-Snacks CLI speaks the same plain, scannable console grammar—matching the `D · Terminal Token` badge aesthetic on the web:

| Prefix | Token | Truecolor Dark | Truecolor Light | 16-Color ANSI | `NO_COLOR` / Pipe |
|---|---|---|---|---|---|
| `[ok]` | `signal` | `#3DDC97` | `#127247` | Green (`32`) | `[ok]` plain text |
| `[!]` | `accent` | `#FFC247` | `#885800` | Yellow (`33`) | `[!]` plain text |
| `[x]` | `fault` | `#FF5C6C` | `#B91C2E` | Red (`31`) | `[x]` plain text |
| `[i]` | `steel-ink` | `#74B8E8` | `#164669` | Cyan (`36`) | `[i]` plain text |
| `$` | `beacon-ink` | `#FF9254` | `#AD3D0A` | Bright Red (`91`) | `$` plain text |

- **`NO_COLOR` & Non-TTY:** Always strip ANSI escape codes when `NO_COLOR` is set (any non-empty value), `TERM=dumb`, or stdout is not a TTY. Because every line starts with a bracketed ASCII tag (`[ok]`, `[!]`, `[x]`, `[i]`), meaning never depends on color.
- **Standard Flags & Exit Codes:** Support `--help`, `--version` (`<tool> vX.Y.Z`), and `--json` for machine-readable output where practical. Exit `0` on success, `1` on runtime failure, and `2` on invalid usage/arguments.

---

## 12. UI States, Layer Scale & Print / Transparency

### Welcome, work and About

Use `.rfs-welcome` with `.rfs-welcome-copy` on a solid surface and `.rfs-welcome-art` alongside. When the container is narrower than 38 rem, the image moves below the action. Use decorative alt text (`alt=""`) when the copy explains the task. A welcome or empty screen should name the next action.

Move keyboard focus to the workspace on entry and restore it to the action on return. Keep lists, forms and progress on opaque surfaces. Keep the header fixed above the scroll region. If a task can stop, handle cancellation during the work and surface a retry. Keep reports until the user clears them or closes the tab.

Use `.rfs-about-art` for a short landscape in an About dialog. Keep the title, description and Close button visible. Return focus to the opener after Escape or Close. The [starter](https://real-fruit-snacks.github.io/rfs-brand/starter.html) and [app shell](https://real-fruit-snacks.github.io/rfs-brand/#app-primitives) demonstrate these states.

- **Component Kit (`brand/tokens/rfs-components.css`):** Load directly after `rfs.css` for standardized `.rfs-btn*` (including `.rfs-btn-fault` for destructive confirmations), `.rfs-badge` (`D · Terminal Token`), `.rfs-shell` / `.rfs-scroll-region`, `.rfs-dialog`, `.rfs-link-*`, `.rfs-mark-*`, `.rfs-kbd`, `.rfs-callout`, `.rfs-input`, `.rfs-progress`, and `.rfs-state-box`.
- **Scrollbar Placement (App-Shell Rule):** The vertical scrollbar must **never** extend to the top of the screen alongside a top header or navigation bar. Use `.rfs-shell` (`height: 100dvh; overflow: hidden; display: flex; flex-direction: column`) with the header in `.rfs-shell-header` and all scrollable content inside `.rfs-scroll-region` (`flex: 1; min-height: 0; overflow-y: auto`) so the scrollbar begins cleanly at the header's bottom hairline. Style scrollbars with `scrollbar-width: thin` and `scrollbar-color: var(--rfs-sb-thumb) var(--rfs-sb-track)` (≥ 3:1 thumb contrast, high-contrast override under `prefers-contrast: more`, WebKit fallback inside `@supports not (scrollbar-color: auto)`, and `overflow: visible` reset in `@media print`).
- **Zero Native Browser Modals or Popups:** Never use `window.alert()`, `window.confirm()`, or `window.prompt()` in any RFS web app or tool. All dialogs must be branded Cyclorama Dawn HTML `<dialog class="rfs-dialog">` modals opened via `command="show-modal"` / `showModal()` (with `overscroll-behavior: contain` on both `dialog:modal` and `dialog::backdrop`, `overflow: hidden` on `::backdrop`, and `@starting-style` + `transition-behavior: allow-discrete` transitions).
- **Destructive Action Confirmation:** Whenever a user triggers a destructive or irreversible action (deleting a file/record/item, clearing local data, resetting config, overwriting exports), prompt them with a branded `<dialog class="rfs-dialog is-destructive">` asking if they are sure—naming the exact item affected, stating whether it can be undone, placing `autofocus` on the safe **Cancel** button, and styling the confirm action with `.rfs-btn-fault` (Signal Crimson).
- **Standard UI States:**
  - **Empty (`.rfs-state-box.is-empty`):** Dashed `line-strong` border, `[empty]` Steel Terminal Token, plain explanation of what is missing, and one direct next action.
  - **Loading (`.rfs-progress`):** Real semantic `<progress>` paired with `<label>`. Styled with Steel→Beacon fill (`--rfs-horizon-rule`), separate `::-webkit-progress-value` and `::-moz-progress-bar` rules, and a `10s` reduced-motion cadence on `:indeterminate` (never `animation: none`, which collapses fill width in Chromium).
  - **Error (`.rfs-state-box.is-error`):** Subtle Signal Crimson border mix, `[x]` Fault Terminal Token, plain failure cause, and an immediate recovery action.
- **Z-Index Layer Scale:** `--rfs-z-base: 0`, `--rfs-z-sticky: 20`, `--rfs-z-nav: 40`, `--rfs-z-popover: 60`, `--rfs-z-modal: 80`, `--rfs-z-toast: 100`. Never invent arbitrary values like `9999`.
- **Breakpoints:** `--rfs-bp-sm: 36em` (`576px`), `--rfs-bp-md: 56em` (`896px`), `--rfs-bp-lg: 72em` (`1152px`).
- **Reduced Transparency & Print:** `rfs.css` automatically disables glass `backdrop-filter` under `@media (prefers-reduced-transparency: reduce)` (falling back to solid `--rfs-rail`) and forces clean `#FFFFFF` paper ground, `#0D1016` ink, and `break-inside: avoid` blocks under `@media print`.
- **Drop-In App Primitives (`brand/tokens/rfs-components.css`):** Beyond buttons, badges, and states, the kit standardizes `.rfs-code-card` (language header + syntax-highlighted wrapped code), `.rfs-chip` (4px filter chips—zero 99px capsules), `.rfs-toast-region`/`.rfs-toast.is-{ok,warn,fail,info}` (bottom-right `popover="manual"` semantic colored notifications), `.rfs-popover-panel` (viewport-aware anchored action menus with `.is-fault` destructive items), `.rfs-tooltip` (`popover="hint"`), `.rfs-tabs`, native `<details>` `.rfs-accordion`, customizable `base-select` `.rfs-select`, `.rfs-switch`, `.rfs-card`, `.rfs-kv`, and `.rfs-skeleton`.
- **Agent Contract (`brand/BRAND-RULES.md`)** gives agents the Cyclorama Dawn rules. Adapt `templates/repo/AGENTS.example.md` as a local, ignored `AGENTS.md`. Publish contributor instructions in `CONTRIBUTING.md`.

---

## 13. Native Desktop & TUI Mapping

Non-web tools (Rust & Go CLIs, C# Windows apps, PowerShell & Python/Kali CLIs) inherit the exact same **Cyclorama Dawn** tokens:

- **Windows Window Chrome & Icons:**
  - Enable dark titlebars via `DWMWA_USE_IMMERSIVE_DARK_MODE` (`20`) and set `DWMWA_CAPTION_COLOR` (`35`) to `0x00070505` (BGR for `#050507`) in dark mode or `0x00F2EEEA` (`#EAEEF2`) in light mode.
  - Package the product’s multi-size `app.ico` generated by `tools/make-app-icon.py`.
- **Rust Terminal Palette (`anstyle` / Truecolor ANSI):**
  - Prompt `$`: `RgbColor(255, 146, 84)` (`#FF9254`) · Info `[i]`: `RgbColor(116, 184, 232)` (`#74B8E8`) · OK `[ok]`: `RgbColor(61, 220, 151)` (`#3DDC97`) · Warn `[!]`: `RgbColor(255, 194, 71)` (`#FFC247`) · Fail `[x]`: `RgbColor(255, 92, 108)` (`#FF5C6C`) · Mute: `RgbColor(179, 181, 192)` (`#B3B5C0`). Strip ANSI whenever `NO_COLOR` is set or `!stdout.is_terminal()`.
- **Python TUI (`rich.theme.Theme`):**
  ```python
  from rich.theme import Theme
  RFS_THEME = Theme({
      "prompt": "bold #FF9254", "info": "bold #74B8E8",
      "ok": "bold #3DDC97", "warn": "bold #FFC247",
      "fail": "bold #FF5C6C", "mute": "#B3B5C0",
  })
  ```
- **Automated Brand Verification (`tools/verify-brand.py`):** Run before every release (and in `.github/workflows/release.yml`) to check JSON validity, byte-sync across `brand/` and `docs/assets/`, zero `in oklch` gradients, zero `window.alert/confirm/prompt`, `CHANGELOG.md` version coverage, and active-tool parity across `tools.json`, `make-board.py`, and `_repo-covers`.

---

## 14. README & Documentation Standard

Every public repository keeps its `README.md` ultra-minimal (**40–60 lines target**) and moves deeper reference material into versioned in-repo Markdown files under `docs/`.

- **What stays in `README.md` (fixed order, 40–60 lines):**
  1. Title (`# repo-name`) and one-line summary (`≤ 60` chars, sentence case, no period, matching the GitHub repo description).
  2. Adaptive cover (`<picture>` referencing `docs/assets/cover-dark.svg` and `docs/assets/cover-light.svg`).
  3. Shortest real install or run snippet (one concise fenced block).
  4. **3–5 concise bullets** describing what the tool does, what goes in, and what comes out locally.
  5. `## Documentation` with direct relative links to `docs/*.md` (and the live project page if published).
  6. `## License` (short license line).
- **What moves to `docs/*.md`:** Complete CLI flag tables, configuration schemas, architecture notes, examples, tested-platform matrices, known limitations, troubleshooting, and development/build-from-source guides. Prefer clean uppercase filenames such as `docs/USAGE.md`, `docs/CONFIGURATION.md`, `docs/ARCHITECTURE.md`, `docs/TROUBLESHOOTING.md`, and `docs/DEVELOPMENT.md`.
- **Coexistence with GitHub Pages:** Repositories that publish GitHub Pages from `docs/` keep `docs/.nojekyll`, `docs/index.html`, and `docs/assets/` alongside `docs/*.md`. GitHub renders Markdown natively in the repository view while `.nojekyll` leaves `.md` files untouched on Pages.
- **No GitHub Wiki:** Disable the separate GitHub Wiki tab in repository settings (`Settings -> General -> Features -> Wikis`). Keeping all documentation inside `docs/` keeps it local-first in `git clone`, versioned with release tags, reviewable in pull requests, and verifiable by CI link checks.
- **No `shields.io` Badge Walls:** Do not stack colorful third-party status badges under README titles; let the cover, one-liner, and GitHub Actions handle signal.

---

## 15. Data Visualization, Page Archetypes & Media Framing

- **Data visualization** uses six ordered colors. Each has at least 5.8:1 contrast against the chart panel (`--rfs-surface`) in both themes. Check contrast again if the background changes.
  1. `--rfs-viz-1` **Glacial Steel** (`#74B8E8` / `#164669`)
  2. `--rfs-viz-2` **Maritime Beacon** (`#FF9254` / `#AD3D0A`)
  3. `--rfs-viz-3` **Mint Signal** (`#3DDC97` / `#127247`)
  4. `--rfs-viz-4` **Amber** (`#FFC247` / `#885800`)
  5. `--rfs-viz-5` **Signal Crimson** (`#FF5C6C` / `#B91C2E`)
  6. `--rfs-viz-6` **Stage Slate** (`#B3B5C0` / `#474D59`)
  Pair series with direct text labels or distinct dash patterns (`tabular-nums` axes, `1px` `--rfs-viz-grid` hairlines, zero 3D effects or glows).
- **Five Bespoke Page Archetypes:** Never clone one page template blindly across distinct tools. Pick the archetype matching the tool's workflow (full decision tree in [`skills/rfs-brand/references/page-archetypes.md`](skills/rfs-brand/references/page-archetypes.md)): **Interactive Proof Console**, **Safety Matrix & Protocol Spec**, **Topology & Signal Pipeline**, **Editorial Handbook & Ledger**, or **Full-Viewport Offline App**.
- **Screenshots & Redaction:** Default to Dark (`LX 263`) captures (paired with Light `LX 512` for dual-theme apps), omit fake macOS traffic-light dots, and redact real usernames, private paths, live IPs, and tokens using lab-safe placeholders (`10.10.14.5`, `dc1`, `htb_forest`).
- **Portable Repo Verification:** Run `python tools/verify-brand.py --repo <path> [--json]` against any Real-Fruit-Snacks repo to validate README length/summary, adaptive covers, `0.32` light wash, `prefers-reduced-motion`, dark default, zero `in oklch`, zero native popups, zero external CDN fonts, and zero private-repo leaks.

---

*Cyclorama Dawn — Steel & Beacon Orange (`v2.2`). Edit this guide and `brand/tokens/rfs.tokens.json` first; regenerate derived assets second.*
