# Local repository instructions for Real-Fruit-Snacks

Copy this example to an ignored `AGENTS.md` in the working checkout. Put public build and test steps in `CONTRIBUTING.md`.

This repository is part of **Real-Fruit-Snacks** (**RFS**) and follows the **Cyclorama Dawn — Steel & Beacon Orange** brand system (`Real-Fruit-Snacks/rfs-brand` v3.1.1).

## Brand Skill & Machine-Readable References
- **Installable Agent Skill:** `npx skills add Real-Fruit-Snacks/rfs-brand` (`skills/rfs-brand/SKILL.md` with the repository overhaul checklist, local review runner, starter and verifier).
- **Complete rollouts** use `skills/rfs-brand/references/repository-overhaul.md`. Run `python scripts/overhaul.py --repo <target>` from the skill directory. Resume saved progress, inspect and improve the real app alongside Pages and GitHub, and record evidence for every applicable check. Keep remote work within the approved scope and verify the Real-Fruit-Snacks identity before publishing.
- **Live Index & Rules:** https://real-fruit-snacks.github.io/rfs-brand/llms.txt · `rfs-brand/brand/BRAND-RULES.md` · https://real-fruit-snacks.github.io/rfs-brand/

## Core Commitments
1. **Local-first by default:** Operate directly on the user's machine with zero accounts, zero telemetry, and zero third-party CDN calls.
2. **Plain, specific, honest voice:** No emoji, no hype copy, no exclamation marks in headings or descriptions.
3. **Verifiable outputs:** Every command and UI state displays plain inputs, outputs, and explicit status words (`[ok]`, `[!]`, `[x]`, `[i]`).

## Brand & UI Rules (Summary of `rfs-brand/brand/BRAND-RULES.md`)
- **Theme & Motion:** Dark mode (`#050507`, `LX 263`) is the explicit default on every page (`<meta name="color-scheme" content="dark">`); Light (`#F5F7F9`, `LX 512`) is an opt-in toggle. Keep browser animations, `--rfs-ease-detent` mechanical detents, and View Transitions enabled by default.
- **Palette:** Glacial Steel `#1F547A` + Maritime Beacon Orange `#F06E2B`. Always interpolate gradients in Cartesian `in oklab` (never polar `in oklch`).
- **Typography:** Self-hosted `Big Shoulders Stencil` (display), `Albert Sans` (UI/prose), `Azeret Mono` (code/CLI).
- **Product Icons & Favicons (`[dwg] rfs-06`):** Reserve the `RFS` monogram (and its bottom bar) strictly for org hubs. Every standalone tool, web app, tray app, or extension MUST ship its own bespoke Product Icon on the shared `64×64u rx 14` Cyclorama Dawn rising-wash chassis (centered `44×44u` symbol slot, **no bottom bar**, crisp at `16px`) and export all favicons/PWA/desktop `.ico` files via `tools/make-app-icon.py`—never stamp `[RFS] + <NAME>` in headers or favicons.
- **Web UIs, Controls, Loaders & Icons:** Load `rfs.css` then `rfs-components.css` (+ `rfs-motion.js` for jumping radios, console faders, armed latches, LED ladders, and clickable icons); use the 60-icon Precision Silkscreen sprite `rfs-icons.svg` (`24×24`, `1.75px` `square`/`miter`, opt-in `.rfs-icon-live` + bespoke `part-*` verbs) and the 4 native `<progress>` loaders.
- **Code Blocks:** Always display a language header + syntax coloring (`.rfs-code-card` + `.rfs-tok-*`) and wrap by default (`pre-wrap`, `overflow-wrap: anywhere`; `.rfs-code-scroll` opt-in).
- **Badges & Chips:** `D · Terminal Token` (`4px` recessed `code-bg`, `1px` border, bracketed `.k` prefix) — zero `99px` capsule pills or status dots.
- **Scrollbars:** Never extend a vertical scrollbar to the top edge alongside a top header — use `.rfs-shell` (`position: fixed; inset: 0; overflow: clip`) + `.rfs-shell-header` + `.rfs-scroll-region` with `overflow: clip` on `html`.
- **Modals & Toasts:** Strictly forbid `window.alert()`, `window.confirm()`, and `window.prompt()`. Use branded native `<dialog class="rfs-dialog">` modals, and always prompt destructive actions (delete/clear/reset/overwrite) with `<dialog class="rfs-dialog is-destructive">`, `autofocus` on **Cancel**, and `.rfs-btn-fault` confirm. Tint toasts by semantic status (`.rfs-toast.is-{ok,warn,fail,info}`).
- **CLIs:** Respect `NO_COLOR` and non-TTY stdout, keep bracketed ASCII prefixes (`[ok]`, `[!]`, `[x]`, `[i]`), and exit `0` (ok), `1` (runtime), `2` (usage).
- **README, Docs & Verification:** Keep `README.md` ultra-minimal (40–60 lines with a title, `≤ 60`-character summary without a final period, adaptive cover, quick start, 3–5 bullets, docs and license). Keep details in `docs/*.md`. Run `python scripts/verify-brand.py --repo <target>` from the skill directory and require exit `0` before pushing.
