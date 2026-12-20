# RFS repository overhaul

Use this checklist for one repository at a time. Own the work through the last applicable check. A passing file audit covers only a fraction of the product.

## How to run a review

1. Read the target's project instructions, including AGENTS.md when present, and the matching RFS references. Start or resume the local record from the skill directory. Use an absolute path when the checkout is elsewhere.
2. Identify the scope already requested. Use `local` for implementation and testing, `publish` for an authorized source and repository rollout, or `release` when new builds or distribution are also authorized. A scope describes work. It grants no permission. Never extend a previous repo's release approval to a different project.
3. Inspect the starting state, then implement, exercise and repair one section at a time. Continue without waiting for routine design decisions. Follow the product's conventions and the current brand sources. If work is blocked, finish independent items and ask once for the smallest missing decision or sign-in.
4. Fill in the private `inventory.md` created by the runner. For each screen, control and deliverable, log surface, theme, viewport or platform, action, expected result, observed result and proof. Use synthetic inputs. Link screenshots, output files, test counts, commit IDs or public URLs. Keep private data and credentials out of notes.
5. Record a pass only after inspection. Use `na` with a specific reason for an absent surface. A missing test, unavailable platform or failed sign-in is `blocked`. Reopen affected checks after a fix and repeat them. Resolve every applicable failure before declaring the requested scope complete.

```sh
python scripts/overhaul.py --repo ../screen-mark
python scripts/overhaul.py --repo ../screen-mark --record A01 pass "Origin and main checked, baseline 2b8e1ad, local review"
python scripts/overhaul.py --repo ../screen-mark --record D06 na "No browser extension in this project"
python scripts/overhaul.py --repo ../screen-mark --check
```

These are command examples. Replace the path and observations with actual findings. The first run defaults to local scope. Use `--scope publish` or `--scope release` once to extend the review. Rerun without options to resume. The runner writes a private Markdown report and JSON state inside the checkout's Git directory. Use `--json` for automation. It runs the bundled verifier and checks progress. It never commits, pushes, deploys, installs or releases software. Online checks use read-only GitHub queries.

When the staged files or the commit change, the runner reopens GitHub and release checks. Record fresh results for the revision you publish. Use `--new` to archive a completed review and start a separate one.

### What belongs in public

Use the generated `public-files.md` as a starting point. Review all paths, including dotfiles and unchanged directories. Record decisions by file or coherent group in the private inventory. Give each exception a path, purpose, intended audience and decision.

- **Keep in source** when the file supports users, contributors, reproducible builds, testing, packaging, distribution, maintenance or legal obligations. Check references, implicit tooling conventions and documented offline workflows. A filename or a missing text match alone cannot establish that a file is unused.
- **Keep local** for personal agent instructions, working notes, private review evidence, temporary previews, editor state, caches and machine settings. Use a local Git exclude for personal files and shared ignore rules for project outputs. Ignore rules do not untrack existing files.
- **Fix tracked agent instructions** at the root and in subdirectories. Keep local copies of `AGENTS.md` and `AGENTS.override.md`, add both names to `.gitignore`, and use `git rm --cached -- <path>` for each tracked copy. Move public build and test steps to `CONTRIBUTING.md` and fix links. Verify each local file is still present, ignored and absent from `git ls-files`. Exclude local copies from generated downloads and site uploads too.
- **Remove from publication** only after confirming a file is obsolete, duplicated without a consumer or intended solely for local use. Preserve local work, update links and build rules, and review the staged result. Leave uncertain decisions open with the specific dependency to resolve. Never rewrite history as part of a rebrand. If sensitive material is found, stop publication and flag the path privately without copying its contents.
- **Check each destination** separately. A build script can belong in source while being unnecessary on Pages or in an installer. Inspect the actual files selected by deployment jobs, package rules and release archives.

## 01 · Scope and baseline

- [ ] **A01** Confirm the intended repository, remote owner, default branch, starting revision, requested delivery scope and applicable project instructions.
- [ ] **A02** Inspect local changes and active work. Preserve unrelated edits. Record build, test, generation, deployment, signing and update workflows before changing anything.
- [ ] **A03** List every shipped surface and its entry point. Include desktop, web, CLI, extensions, packages, docs, Pages, hosted metadata and downloads. Identify supported operating systems and experimental features.
- [ ] **A04** Run baseline checks and capture the current product with representative local data. Record existing failures separately. Map the primary user journey from discovery through first successful result.
- [ ] **A05** Find old marks, colors, fonts, icon paths, covers, screenshots, cached assets, snippets and obsolete names. Trace generated copies back to their source. Preserve accurate historical release notes.
- [ ] **A06** Review the entire repository file list, including unchanged files, hidden folders, staged changes and potential additions. Identify who needs each group. Flag local instructions, drafts, obsolete CI, duplicate assets, private data and generated clutter. Record what stays public, what stays local and why.

## 02 · Identity and artwork

- [ ] **B01** Choose one public name, slug, action-led description and product-specific visual idea. Make the purpose clear to a first-time visitor. Use the current brand manual and tokens.
- [ ] **B02** Give a product its own recognizable silhouette on the 64 × 64, radius 14 chassis with a centered 44 × 44 symbol. Reserve Sunrise and the bottom bar for organization hubs. Inspect both at 16 px.
- [ ] **B03** Generate the product family from one source SVG with make-app-icon.py. Inspect the SVG, ICO frames, 16/32/48 PNGs, 180 touch icon, 192/512 install icons and 512 maskable safe area as applicable. Review every selectable icon, avatar, shape and theme at its smallest real size. Test the picker, saved selection and each exported file.
- [ ] **B04** Check the actual browser tab, bookmark, manifest paths, install screen, window, taskbar, launcher, tray and installer where shipped. Check transparency and recognizability at actual size on both backgrounds.
- [ ] **B05** Compose adaptive 1200 × 560 README artwork and a 1280 × 640 social image. Use Afterglow, steel ridges and orange accents purposefully. Keep type clear of busy detail. Inspect crops and 400 px previews. For wildlife, check the master, each shipped crop, all exported copies and the full flight for anatomy, spacing, clipped wings and loop seams.
- [ ] **B06** Update light and dark variants together. Verify legibility with still artwork and reduced motion. Replace generic mockups and stale screenshots with representative, sanitized product output.

## 03 · Shared interface and accessibility

- [ ] **C01** Compare the full interface against current Steel and Beacon Orange tokens. Check matte dark default, opt-in light, persistence across reloads and windows, and the first paint before scripts run.
- [ ] **C02** Check the type hierarchy, local fonts, fallback, text scaling, tabular numbers, spacing, alignment, line lengths, border weights, corners and consistent icon geometry on every surface.
- [ ] **C03** Exercise every button, text link, menu, field, slider, toggle, tooltip, keyboard shortcut and icon. Inspect idle, hover, focus, pressed, selected, disabled, busy, success and error states as applicable.
- [ ] **C04** Measure rendered text over actual fills in both themes, including nested labels and icons in links styled as buttons. Target 4.5:1 for ordinary text and 3:1 for large text, controls and focus cues. Check the whole gradient. Inspect screenshots in light and dark system contrast themes. Confirm that actual letters, icons and keyboard hints remain visible at rest, on hover, on focus, while pressed and when disabled. Match every chart pattern to its legend.
- [ ] **C05** Complete primary flows without a pointer. Check names, reading and tab order, focus visibility and return, Escape, live status announcements, shortcut conflicts, and information conveyed without color alone.
- [ ] **C06** Test empty, populated, long, loading, partial, offline, denied, invalid and retry states. Explain the affected item, status and next action. Verify cancellation leaves data intact.
- [ ] **C07** Review destructive flows with disposable fixtures. Name the target and consequence. Default focus to Cancel. Use branded dialogs and semantic feedback. Test both cancellation and confirmation.
- [ ] **C08** Watch each animation from start to finish, including interrupted and repeated actions. Compare midpoint and endpoint, speed, easing, progress and bounds. Scrub where available. Check reduced motion and a complete final state.
- [ ] **C09** Check narrow and wide layouts, large text, long names, touch targets, scroll containment, sticky headers, clipped menus and overlays. Keep key actions reachable. Remove redundant controls and unexpected scroll-driven changes. Compare shared controls and frames before, during and after every tab, item, filter, paging and feedback change. Require the same position, size and corner radius at fixed settings. Include shorter and longer copy, both themes and 200% text. Record measurements and check that all content stays reachable.

## 04 · Installed product and runtime

- [ ] **D01** Run the real product, a representative library consumer or the primary reader journey for a docs-only repo. Exercise its main task end to end with a clean profile and inspect the actual output. A marketing demo alone cannot pass this check.
- [ ] **D02** Inspect desktop first launch, main window, editor or overlay, toolbars, shortcuts, context menus, tray, notifications, history, settings, about, help and updater in both themes where available.
- [ ] **D03** Test minimum window size, high DPI, display scaling, monitor edges and multiple screens where supported. Check native focus, selection, cursor, resizing and controls against real content.
- [ ] **D04** Verify open, edit, undo, redo, copy, save, export, cancel, reopen and recovery wherever supported. Check that previews match saved files and settings survive restart without changing user data.
- [ ] **D05** Exercise CLI or TUI help, version, real output, invalid usage, runtime errors, piping, narrow terminals, NO_COLOR and non-TTY behavior. Preserve machine-readable output, documented exit codes and compatibility.
- [ ] **D06** For extensions and installed web apps, inspect manifest, action icons, popup, options, permission wording, install, offline launch and update. Check each supported host and avoid expanding permissions for branding.
- [ ] **D07** For libraries, APIs, services and integrations, run the documented example against a safe local fixture. Verify package metadata, generated docs, public names, error messages and compatibility with existing consumers.
- [ ] **D08** Verify runtime privacy promises. Keep local work local, explain intentional network actions, avoid new tracking or external asset calls, and check that sensitive inputs stay out of logs, samples and screenshots.

## 05 · Site, Pages and demos

- [ ] **E01** Choose a layout that explains this product. Show the name, purpose, real result, primary action, supported systems and honest limitations above or near the first scroll.
- [ ] **E02** Check every route from the top down, including navigation, anchors, deep links, search, footer, theme switch, 404 handling, project subpath and back or forward navigation. Keep navigation stable during scroll.
- [ ] **E03** Test the core demo and all alternate modes with pointer, keyboard and touch where supported. Verify reset, prompts, copy feedback, generated downloads and failure recovery against the actual product.
- [ ] **E04** Keep essential shortcuts and instructions visible next to the task. Match tool names, keys and behavior to the app. Confirm disclosure controls reveal secondary detail and preserve the user's chosen state.
- [ ] **E05** Inspect 320 px and 390 px phones, tablet and desktop widths, both themes, portrait and landscape, and 200% zoom. Check 44 px touch targets, wrapping, actual horizontal overflow and safe spacing around artwork.
- [ ] **E06** Check local RFS styles, motion, icons, fonts and licenses. Verify typography after loading, a usable fallback, visible link underlines, wrapped code with language labels and syntax colors, and accessible copy buttons.
- [ ] **E07** Check title, description, canonical and social URLs, image dimensions and alt text, accurate structured data, sitemap and indexability. Keep private material private. Validate manifest paths and theme colors.
- [ ] **E08** Serve the production output locally. Review console and network failures, large assets and layout shifts. Test fresh and cached loads, offline behavior where promised, and cache invalidation for changed assets.

## 06 · README and supporting material

- [ ] **F01** Keep the README to 40–60 lines with the title, a plain one-line summary of at most 60 characters without a final period, adaptive cover, quick start, 3–5 useful points, help links and license.
- [ ] **F02** Render the README in both GitHub themes. Check relative links, alt text, heading anchors, cover loading, wrapping and the first screen on mobile. Use clear verbs and remove hype, emoji and badge clutter.
- [ ] **F03** Execute the documented quick start in an isolated environment. Confirm prerequisites, file names, supported platforms, shortcuts, paths, flags, outputs and troubleshooting match the delivered version.
- [ ] **F04** Put detailed usage, configuration, development, upgrade, removal and known limitations in versioned docs. Update current examples, diagrams, screenshots, translations and in-app help together.
- [ ] **F05** Align manifests, installer descriptions, CLI help, README and repository summary. Audit issue forms, PR template, contribution guidance, security contact, license and third-party acknowledgments without overwriting project-specific terms.
- [ ] **F06** Check catalog entries, project cards, profile artwork and related links for stale names or icons. List any needed cross-repository work separately unless that work is already authorized.

## 07 · Local verification and delivery plan

- [ ] **G01** Run the bundled verifier on the target. Resolve violations, investigate every warning and record any justified exceptions. Review the complete surface inventory against actual results.
- [ ] **G02** Run the project's format, lint, type, build, test and integration checks for supported platforms. Record commands, result counts and pre-existing issues. Exercise the changed workflows with representative fixtures.
- [ ] **G03** Regenerate assets from source, repeat generation and review drift. Check all internal and external destinations, download names, archives, generated paths, version strings and target-specific file casing.
- [ ] **G04** Compare before and after views at equal sizes in both themes. Review every item in the interaction inventory, fix defects and retest affected neighbors. Add repeatable regression tests for fragile behavior.
- [ ] **G05** Inspect the final diff and staged files for scope, accidental private data, unrelated files and local artifacts. Confirm rollback steps and preserve user work. Record the tested revision or exact working changes.
- [ ] **G06** Recheck the complete Git tree, including tracked files matching ignore rules. Keep AGENTS.md and AGENTS.override.md out of Git, Pages and downloads. Resolve flagged files and verify any exceptions. After cleanup, run builds, tests and link checks from a clean copy of the proposed source.

## 08 · GitHub and publishing

- [ ] **H01** Before any remote write verify the authorized destination and account. For RFS use only Real-Fruit-Snacks. Match the active GitHub login, git author and committer, push identity and browser account for browser edits. Stop remote writes on any mismatch.
- [ ] **H02** Confirm the user's requested delivery mode, branch policy, required checks and tag effects. Publish only the reviewed changes through that path. Verify the remote diff, author and commit. Keep existing release ownership intact.
- [ ] **H03** Align the About description with the README. Set the correct homepage and accurate topics, typically 10–15 for tools or 5–10 for hubs. Check platform, language, domain and local-first claims for accuracy.
- [ ] **H04** Review website, documentation, issues, discussions, wiki, support links, featured releases and packages for consistency. Preserve existing content and settings outside the requested scope. Never archive a repo as a branding step.
- [ ] **H05** Upload the new 1280 × 640 social preview in repository settings when needed. Compare the actual saved image and public image URL with the intended art. A custom-image flag alone cannot identify stale art.
- [ ] **H06** Verify Pages source, build, base path, canonical URL, custom domain if used, and deployment status. Check the publicly served bytes or visible revision independently of the local preview.
- [ ] **H07** Follow CI and publication jobs for the exact commit until they finish. Investigate failures and rerun affected checks. Verify the published README, About section, topics and homepage from the public repository.
- [ ] **H08** Revisit the live site after deployment. Test normal refresh and a fresh load, both themes, primary hover, keyboard flow, small-screen layout, tab icon, sharing image and key links. Keep revision and URL evidence.
- [ ] **H09** Run the final check to match the published default branch’s Git tree to the reviewed commit. Confirm excluded files are absent and required files remain. Compare each deployed site or package with its intended file list.

## 09 · Release and distribution

- [ ] **I01** Confirm release authorization for this repo, target platforms, version, release channel and updater effects. Review release notes, checksums, signing requirements, workflow credentials ownership and previous stable fallback before tagging.
- [ ] **I02** Align versions across manifests, lockfiles, about screen, changelog, site, download URLs and update metadata. Confirm a unique tag and exact tested source commit. Avoid replacing existing published files.
- [ ] **I03** Build every supported distribution format from the reviewed source. Inspect embedded icons, executable metadata, launchers, shortcuts, install paths, archive layout and bundled dependencies.
- [ ] **I04** Test clean install or extraction, first run, upgrade from an earlier version, settings retention and removal in a disposable environment for each supported platform. Verify the packaged app runs and performs its main task.
- [ ] **I05** Verify hashes, signatures and update manifests against actual candidate files where provided. Confirm architecture and platform mapping, version ordering and stable versus prerelease behavior.
- [ ] **I06** After checks pass, publish the approved release under the verified maintainer identity. Confirm workflow success, tag target, release author, asset uploaders and expected file list. Check that automation did not replace maintainer uploads.
- [ ] **I07** Fetch public downloads through the actual website and release links. Compare sizes and digests with tested files, verify signed metadata where used, and smoke-test the distributed build independently.

## 10 · Final review

- [ ] **J01** Rerun the requested scope check. Reconcile every open, blocked, skipped or stale item against the evidence. Confirm no material defect remains undisclosed. Recheck changed surfaces after the last fix.
- [ ] **J02** Deliver a concise record of completed surfaces, verification results, URLs or local artifacts, revision and version, decisions, exceptions, remaining blockers and rollback path. Distinguish local work, deployed changes and verified releases.
