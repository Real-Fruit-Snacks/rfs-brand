# Per-repo settings checklist (Settings -> General)

This page covers repository settings. For a complete refresh, start with the [RFS repository checklist](../../skills/rfs-brand/references/repository-overhaul.md). Apply changes within the authorized scope and preserve existing project content.

- [ ] **Description** — byte-identical to README line 1 and the package manifest (`Cargo.toml`, `pyproject.toml`, `package.json`). <= 60 chars, sentence case, no period, no emoji.
- [ ] **Website** — project page URL if published, otherwise blank.
- [ ] **Topics** (tools 10–15, hubs 5–10; GitHub max 20) — 1 language + 1–2 platform + 3–5 domain + audience + honest `<tool>-alternative`, plus `local-first` on every repo. Reuse existing topic slugs (`github.com/topics/<name>`). See `skills/rfs-brand/references/discoverability.md`.
- [ ] **Cover + social preview** — fill in `docs/assets/cover.toml`, run `python3 ../rfs-brand/tools/make-cover.py docs/assets/cover.toml`, commit `cover-*`, and upload `docs/assets/social-dark.png` (1280x640).
- [ ] **Brand contract & templates** — the [shared security policy, issue forms and PR template](https://github.com/Real-Fruit-Snacks/.github) apply unless the project has its own. Add `SECURITY.md` or the `.github/` templates only for something specific to the project. Ignore `AGENTS.md` and `AGENTS.override.md` at every level. Keep contributor guidance in `CONTRIBUTING.md`. For web UIs, load `rfs.css`, `rfs-components.css`, and `rfs-icons.svg`.
- [ ] **Public files** — review the full Git tree, tracked files matching ignore rules, new additions and deployment contents. Keep only files with a documented purpose for each destination. Preserve local copies of private working files. Verify a clean build and the final published tree.
- [ ] **README & Docs** — keep `README.md` ultra-minimal (40–60 lines per `BRAND.md` §14; `## Documentation` ends with an Issues link, `## License` is the last section), place detailed reference and guides in versioned `docs/*.md`, and **disable GitHub Wiki** (`Settings -> General -> Features -> Wikis` unchecked).
- [ ] **Pages head** — `<title>repo — description</title>`, meta description <= 160 chars, canonical URL, and `SoftwareApplication` JSON-LD between `<!-- rfs:jsonld -->` markers (free offer, no ratings). See `discoverability.md` §5.
- [ ] **Catalog sync** — add or update the entry in `Real-Fruit-Snacks.github.io/tools.json` and `Real-Fruit-Snacks/art/make-board.py`.
- [ ] **Releases** — SemVer tag `vX.Y.Z`, release title equals tag, direct binaries/archives when applicable.
- [ ] **Retiring** — archive on GitHub (read-only) and move the repo into `retired` in `tools.json`.
- [ ] **Default branch** — `main`.
