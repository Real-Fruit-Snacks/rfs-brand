# RFS Brand Audit Rubric & Verification Workflow

For a full refresh, use the [repository overhaul checklist](repository-overhaul.md) to track the product, site, documentation, GitHub presence and distribution. This rubric helps triage findings. Run the automated verifier before pushing.

## Automated Audit Command

```sh
# Standalone (bundled inside this skill—works in any repo without cloning rfs-brand)
python scripts/verify-brand.py --repo <path-to-repo>

# Machine-readable JSON output
python scripts/verify-brand.py --repo <path-to-repo> --json

# Inside the rfs-brand repo itself + sibling org repos
python tools/verify-brand.py --workspace <staging-parent-dir>
```

## Priority Review Rubric

### CRITICAL (Must Fail Build / Block Push)
- **Local agent instructions** must stay out of Git and published files. Preserve `AGENTS.md` and `AGENTS.override.md` locally, remove tracked copies from the index and exclude both names before staging. Put contributor checks in `CONTRIBUTING.md`.
- **Polar `in oklch` gradients:** Any `gradient(... in oklch ...)` causes hue drift between Glacial Steel and Beacon Orange. Replace with Cartesian `in oklab` (`var(--rfs-in-oklab)`).
- **Native browser popups:** Any `window.alert()`, `window.confirm()`, or `window.prompt()` in app JS (vendored WASM/third-party engines excluded). Replace with `<dialog class="rfs-dialog">`.
- **External CDN font/script calls:** Zero `fonts.googleapis.com`, `cdn.jsdelivr.net`, or analytics beacons. Self-host WOFF2 fonts locally.
- **Wrong default color scheme:** Web pages must declare `<meta name="color-scheme" content="dark">` (`#050507`) as the explicit default.
- **Private repo leaks or unredacted personal data:** Zero references to private repositories, real local user directories, or live secrets.
- **Missing destructive confirmation:** Any delete, clear, reset, or irreversible overwrite must open `<dialog class="rfs-dialog is-destructive">` with `autofocus` on **Cancel** and `.rfs-btn-fault` confirm.

### HIGH (Fix Before Shipping)
- **Outdated covers or missing motion guard:** `docs/assets/cover-light.svg` must use the `0.32` Cyclorama floor wash (not legacy `0.14`) and wrap animations inside `@media (prefers-reduced-motion:no-preference)`. Regenerate via `tools/make-cover.py`.
- **Top-clipping scrollbars:** Pages with top navigation chrome must isolate scrolling inside `.rfs-scroll-region` / `.stage-main` below the header hairline.
- **Mobile horizontal overflow:** Verify `scrollWidth <= innerWidth` at `390×844` in both Dark and Light modes, and ensure interactive targets meet `44px` height on mobile.
- **Parent `RFS` mark cloned as a product icon or favicon:** Standalone tools, web apps, desktop tray utilities, and browser extensions must ship their own bespoke Product Icon (`[dwg] rfs-06`) on the shared `64×64u rx 14` Cyclorama Dawn chassis and generate all favicons/touch/PWA/desktop `.ico` files from it via `tools/make-app-icon.py`—never stamp `[RFS] + <NAME>` in headers, browser tabs, or Windows `.ico` files. Reserve `rfs-mark-*.svg` strictly for org hubs (enforced automatically by `verify-brand.py --repo`).
- **Legacy icon strokes or fake OS chrome:** Replace `1.65` icon strokes with `1.75px` `square`/`miter` icons from `rfs-icons.svg`; strip any macOS traffic-light dots from terminal frames.
- **README drift:** Keep `README.md` at 40–60 lines, `<= 60`-char one-liner with no trailing period, `<picture>` dark/light covers, zero `shields.io` walls, and zero emoji or banned hype words.

### MEDIUM (Polish & Cohesion)
- **Visual distinction:** Confirm the tool's GitHub Pages layout uses the archetype best suited to its domain (see `references/page-archetypes.md`) rather than cloning another tool's page verbatim.
- **Light-mode visual parity:** Toggle to `LX 512 Light` and verify marks, covers, Mermaid configs, avatars, and charts all adapt cleanly with `>= 4.5:1` text contrast and `>= 3:1` border contrast.
- **Code block ergonomics:** Confirm framed snippets show a language header badge, syntax roles (`.rfs-tok-*`), wrap cleanly on mobile (`pre-wrap`), and expose an accessible Copy button with `role="status"` feedback.
- **Hardware controls, loaders & icon motion:** Load `rfs-motion.js` when using Jumping Radios (`[data-rfs-radio-jump]`), `.rfs-fader`, `[data-rfs-arm]`, `.rfs-led-ladder`, `.rfs-progress-ring`, or opt-in `.rfs-icon-live` icons; keep `progress.rfs-progress-ring` overrides on `background-image:` (never `background:` shorthand) so the center stays hollow, and use canonical `part-*` verbs from `references/motion-and-icons.md`.
