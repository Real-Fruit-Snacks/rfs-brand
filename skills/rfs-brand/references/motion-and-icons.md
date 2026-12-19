# RFS Motion Choreography, 60-Icon Verb Table & CAD Geometry

Canonical reference for `--rfs-ease-detent` hardware controls, the 4 upgraded native `<progress>` loaders, all 60 Precision Silkscreen icons with their bespoke `part-*` click verbs, the 6 CAD geometric drawings (`[dwg] rfs-01`–`rfs-06`) including bespoke Product & Application Icons, and the 3-tier SVG art motion contract.

## Review the movement

Inspect the rendered first, middle and final frames of each state. Use the [landscape studies](https://real-fruit-snacks.github.io/rfs-brand/#film-studies) as a reference.

1. **Trajectory.** Reverse a drawer halfway through. The position stays continuous along one axis. Check the final edge and focus ring.
2. **Depth.** Keep the workspace fixed behind the moving surface. Follow its shadow, clipping and any reflections through the whole move.
3. **Feedback.** Press twice, cancel, wait for a slow result and simulate failure. Show actual progress, confirm only completed work and keep the result readable.
4. **Playback.** Compare both sides of every loop seam. Check the still and reduced-motion versions with a keyboard. Keep video silent and opt-in. Warn about flashes before Play, stop on tab changes and pause offscreen.

## 1. Mechanical Detent Curves & Timing Tokens

| Token | Value | Use |
|---|---|---|
| `--rfs-ease` | `cubic-bezier(0.16, 1, 0.3, 1)` | Standard exits/entrances, fades, panel glides |
| `--rfs-ease-detent` | `linear(0, 0.21 8%, 0.64 19%, 0.94 31%, 1.035 44%, 1.02 58%, 0.996 74%, 1)` | Tactile 3.5% mechanical seat settle (checkboxes, switches, icon detents; pairs with `--rfs-ease-detent-fallback`) |
| `--rfs-ease-in-out` | `cubic-bezier(0.65, 0, 0.35, 1)` | Symmetrical loops, meridian spin, loader beams |
| `--rfs-ease-exit` | `cubic-bezier(0.7, 0, 0.84, 0)` | Dismissals, drawer close |
| `--rfs-dur-fast` / `base` | `150ms` / `250ms` | Hover states, badge feedback, focus transitions |
| `--rfs-dur-detent` / `jump` | `340ms` / `360ms` | Hardware control locks & ballistic radio jumps |
| `--rfs-dur-slow` | `520ms` | Hero horizon rule draw, view transitions |

## 2. `rfs-motion.js` Controller Attributes & 4 Upgraded Loaders

Load `<script src="assets/rfs-motion.js"></script>` (zero dependencies) to auto-enhance:
- `[data-rfs-radio-jump="reticle|aperture"]` — 60fps compositor ballistic arc between 2–4 compact radio options.
- `[data-rfs-segmented]` — sliding segmented cue carriage with arrow-key support.
- `.rfs-fader` (`[data-rfs-fader]`) — syncs `--control-value`, `--attr-min`, `--attr-max`, and `aria-valuetext`.
- `[data-rfs-arm]` — two-stage destructive confirmation latch (`idle` -> `armed` -> `done`, auto-disarms after 3s).
- `[data-rfs-led-ladder]` — 20-cell hardware Patch-Bay LED progress bar (`window.RFS.setLadder(el, pct | null)`).
- Use `data-rfs-live-scrub="true"` on the parent for direct manipulation. With reduced motion, show a static indicator and a status word such as “Working” when the total is unknown.
- `progress.rfs-progress-ring` — hollow conic ring via `background-clip: border-area`. **Gotcha:** always override indeterminate/100% fills with `background-image:` (never `background:` shorthand, which resets `background-clip` and fills the center solid).
- `[data-rfs-icon-click]` runs the inline SVG parts with the Web Animations API. The lock toggles, the faders cycle through three positions, and the gear turns one tooth per press. Copy briefly shows a check. These states still work with reduced motion.

Use the icon browser’s **Motion button** HTML or insert `innerLive` from `icons.json`, falling back to `inner`. A sprite reference cannot expose the individual moving parts. For programmatic previews, `RFS.getIconMotion(host)` returns the label and duration in milliseconds. Use `RFS.triggerIconMotion(host)` to play and `RFS.stopIconMotion(host, true)` to return to the starting position.

## 3. Canonical 60-Icon Library & Bespoke `part-*` Verbs

Every icon lives in `rfs-icons.svg` (`#rfs-i-<name>`) and `brand/icons/<name>.svg` on a `24×24u` optical grid (`2u` inset, `1.75px` `square`/`miter`). Calm by default; opt in with `.rfs-icon-live` + `data-rfs-motion="<verb>"` + `data-rfs-icon-click`.

### UI & Navigation (10)
| Icon (`name`) | Motion Verb (`data-rfs-motion`) | Search Tags |
|---|---|---|
| `arrow-right` | `part-arrow-r` | next, forward, go, direction |
| `arrow-left` | `part-arrow-l` | back, previous, return, direction |
| `arrow-up-right` | `part-launch` | external, open, link, launch |
| `chevron-down` | `part-chev-d` | expand, dropdown, accordion, more |
| `chevron-right` | `part-chev-r` | next, breadcrumb, disclosure, step |
| `menu` | `part-menu` | hamburger, nav, drawer, lines |
| `close` | `part-close` | x, dismiss, cancel, clear |
| `search` | `part-scan` | find, filter, lookup, magnifier |
| `filter` | `part-funnel` | funnel, sort, query, refine |
| `sliders` | `part-faders` | dmx, faders, controls, console, tune |

### Actions & Controls (10)
| Icon (`name`) | Motion Verb (`data-rfs-motion`) | Search Tags |
|---|---|---|
| `plus` | `part-plus` | add, new, create, insert |
| `minus` | `part-compress` | remove, subtract, collapse |
| `edit` | `part-write` | pencil, write, rename, modify |
| `trash` | `part-lid` | delete, remove, destroy, confirm |
| `copy` | `part-copy` | clipboard, duplicate, clone |
| `check` | `part-draw-ok` | ok, done, confirm, valid |
| `refresh` | `part-spin` | sync, reload, retry, port-sync |
| `download` | `part-plunge` | save, export, install, fetch |
| `upload` | `part-upload` | import, push, publish, send |
| `share` | `part-share` | export, forward, distribute |

### Files & Code (10)
| Icon (`name`) | Motion Verb (`data-rfs-motion`) | Search Tags |
|---|---|---|
| `file` | `part-page` | document, note, markdown, page |
| `file-code` | `part-brackets` | source, script, toml, json, config |
| `folder` | `part-folder` | directory, workspace, path, project |
| `archive` | `part-box-lid` | zip, tar, retired, box, bundle |
| `terminal` | `part-prompt` | cli, shell, console, pwsh, zsh |
| `code` | `part-code` | brackets, syntax, html, dev |
| `git-branch` | `part-branch` | repo, branch, version, vcs |
| `diff` | `part-diff` | compare, patch, changes, plus-minus |
| `package` | `part-crate` | release, crate, pwn-shop, artifact |
| `book` | `part-book` | docs, manual, playbook, guide |

### Security & System (10)
| Icon (`name`) | Motion Verb (`data-rfs-motion`) | Search Tags |
|---|---|---|
| `shield` | `part-armor` | privacy, local, protect, firewall |
| `shield-check` | `part-verify` | verified, sha256, signed, trusted |
| `lock` | `part-shackle` | private, encrypted, mtls, secure |
| `unlock` | `part-unlatch` | open, public, access |
| `key` | `part-key-turn` | token, auth, credentials, passphrase |
| `certificate` | `part-seal` | certapi, x509, store, badge |
| `eye` | `part-blink` | view, preview, visible, inspect |
| `eye-off` | `part-slash` | hide, mask, redact, secret |
| `cpu` | `part-cpu` | hardware, local, rust, native, chip |
| `settings` | `part-ratchet` | gear, config, preferences, options |

### Network, Media & Tools (10)
| Icon (`name`) | Motion Verb (`data-rfs-motion`) | Search Tags |
|---|---|---|
| `globe` | `part-globe` | web, browser, offline, dns |
| `wifi` | `part-arcs` | network, signal, vpn, port |
| `server` | `part-rack` | daemon, localhost, host, node |
| `link` | `part-link` | url, chain, connect, anchor |
| `capture` | `part-shutter` | screenshot, screen-mark, crop, crosshair |
| `image` | `part-photo` | png, svg, photo, cover, artwork |
| `video` | `part-rec` | carify, ffmpeg, usb, media, encode |
| `play` | `part-play` | start, run, replay, motion |
| `pause` | `part-pause` | stop, freeze, wcag, board |
| `volume` | `part-waves` | audio, aac, sound, speaker |

### Status, Theme & Time (10)
| Icon (`name`) | Motion Verb (`data-rfs-motion`) | Search Tags |
|---|---|---|
| `check-circle` | `part-draw-ok` | ok, success, synced, pass |
| `alert-triangle` | `part-warn` | warn, warning, caution, destructive |
| `x-circle` | `part-draw-x` | error, fail, fault, blocked |
| `info` | `part-info` | note, help, details, stdout |
| `sun` | `part-sun` | light, day, lx512, alabaster |
| `moon` | `part-moon` | dark, night, lx263, blackout |
| `clock` | `part-clock` | time, timer, dwell, schedule, interval |
| `calendar` | `part-cal` | date, changelog, release, orders |
| `bell` | `part-chime` | notify, alert, webhook, status |
| `pin` | `part-pin` | featured, fixed, bookmark, lock |

## 4. Six CAD Engineering Drawings (`[dwg] rfs-01`–`rfs-06`)

| Sheet | Subject | Locked Dimensions | Clear Space / Safe Rule |
|---|---|---|---|
| **`[dwg] rfs-01`** | Sunrise tile | 64 × 64 units, radius 14, 22-unit lettering above a segmented baseline | Leave 14 units clear on each side. Use only for RFS hubs. |
| **`[dwg] rfs-02`** | Sunrise lockups | Horizontal 400 × 64 units with a 16-unit gap. Stacked 300 × 180 units. | Leave 25% of the height clear on all sides. Below 160 px wide, use the tile. |
| **`[dwg] rfs-03`** | Silkscreen Icon Grid | `24×24u` (`2u` inset = `20×20u` live), `1.75px` `square`/`miter`, `17u` sq/Ø keylines | `>= 44×44px` minimum touch target (`10px` tap apron per side) |
| **`[dwg] rfs-04`** | Repo Cover v2 | `1200×560` README (`rx 12`), `480px` title column, full-width Afterglow or `528×448` framed panel, `0.32` light wash | `1280×640` (`2:1`) Social OG adds `+40px` bleed; must read at `400px` card width |
| **`[dwg] rfs-05`** | App-Shell & Controls | `100dvh` `.rfs-shell`, `64px` `.rfs-shell-header`, `4px` token badge, `2px` focus + `3px` offset | Scrollbar begins strictly at `y = 64px` (`overflow: clip` on `html`); `>= 44×44px` target |
| **`[dwg] rfs-06`** | Product & App Icon | `64×64u` `rx 14` shared chassis, centered `44×44u` symbol zone (`10u` margin), steel facets and a Beacon accent (no internal bar) | `>= 14u` clear space + `Ø 51.2u` (`80%`) maskable safe circle; crisp at `16×16px`; zero `RFS` cloning |

## 5. Product Icons, Favicons & App Mark Contract (Never `[RFS] + <NAME>`)

- **Boundary:** Only org hubs (`Real-Fruit-Snacks`, `real-fruit-snacks.github.io`, `rfs.tools`, `rfs-brand`, `rfs-themes`) use `rfs-mark-*.svg` (and its segmented baseline). Every standalone tool, web app, tray utility, or browser extension ships its own bespoke Product Icon and derives all favicons from that same SVG (canonical references: `open-file`'s chess rook, `screen-mark`'s capture brackets + diagonal Beacon arrow).
- **Product tile** uses a 64-unit square with a 14-unit corner radius, a 1.25-unit rim and a subtle steel wash over `#050507` or `#FFFFFF`. Center a distinctive silhouette in the 44-unit slot, use steel facets and one Beacon detail, and omit the organization bar. Check the 16 px version and the circular mask. Use `#F5F7F9` for the primary glyph on a dark tile and `#0D1823` on a light tile. Compare the drawings in `#app-icons`.
- **Header, Favicons & Multi-Surface Exports (`tools/make-app-icon.py`):** Render `[Product Tile] + APP-NAME` (`aria-hidden="true"` / `alt=""` when adjacent to visible text), keeping `Real-Fruit-Snacks` credit quietly in the footer/eyebrow. Generate the full kit from one `icon.svg` master with `python scripts/make-app-icon.py --svg icon.svg --out docs/` (bundled in this skill; `tools/make-app-icon.py` inside the `rfs-brand` repo): `icon.svg`, `favicon.ico` (`16/32/48`), full-bleed `rx 0` `apple-touch-icon.png` (`180×180`), `icon-192.png`, `icon-512.png`, full-bleed `rx 0` `icon-maskable-512.png` (`80%` / `Ø 51.2u` safe circle), and Windows `app.ico` (`16–256`, `--desktop-ico`). Link in `<head>` with `<link rel="icon" href="favicon.ico" sizes="32x32">`, `<link rel="icon" href="icon.svg" type="image/svg+xml">`, `<link rel="apple-touch-icon" href="apple-touch-icon.png">`, and `<link rel="manifest" href="manifest.webmanifest">`.

## 6. Three-Tier SVG Art Motion Contract (Static-First Invariant)

1. **Static Standard (`0ms`, zero `<style>` keyframes):** social previews (`social-*.png`), avatars, favicons, print.
2. **Animated One-Shot (`<= 1.4s` banners, `<= 3.5s` repo covers, plays once):** README covers and headers.
3. **Afterglow** (`afterglow-{dark,light}.svg`) uses an 18-second loop. Show the PNG by default, provide accessible play and stop controls, and respect reduced motion.
- **Static-First Rule:** Base SVG DOM outside `@media (prefers-reduced-motion: no-preference)` must always render the complete finished still frame.
