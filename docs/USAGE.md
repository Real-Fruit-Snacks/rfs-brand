# Using & Regenerating rfs-brand

Complete download links, repository layout, asset regeneration commands, and new-repository onboarding steps for **Real-Fruit-Snacks** (`rfs-brand`).

## Repository Layout

| Path | What it is | Who reads it |
|---|---|---|
| [`assets/`](../assets/) | Landscape artwork, banners, lockups, and marks | Profile README, external docs |
| [`brand/`](../brand/) | Full asset kit — marks, lockups, social previews, web icons, CSS/DTCG/Tailwind/TS/JSON tokens, component stylesheet, and `BRAND-RULES.md` | Any repo or site in the org |
| [`skills/rfs-brand/`](../skills/rfs-brand/) | Installable skill with references, the overhaul checklist and local review tools | Claude Code, Codex, Cursor, Antigravity |
| [`templates/repo/`](../templates/repo/) | Ultra-minimal README template, `AGENTS.example.md`, `cover.toml` starter, `SECURITY.md`, GitHub templates, and settings checklist | Starting or updating a repository |
| [`tools/`](../tools/) | `make-marks.py`, `make-icons.py`, `make-cover.py`, `make-org-art.py`, `make-afterglow.py`, `make-avatar.py`, `make-tokens.py`, `make-app-icon.py`, and `verify-brand.py` | Regenerating and verifying all vector, icon, token, and raster brand art |
| [`BRAND.md`](../BRAND.md) | Authoritative guide: color, typography, mark, principles, covers, motion, data viz, and README/docs rules | Anyone touching the brand |

## Release Downloads

The v3.3.2 release includes the source and previews, standalone kit files, full-size media and a SHA-256 checksum list. Download only the files you use.

| File | Link |
|---|---|
| Full brand kit | https://github.com/Real-Fruit-Snacks/rfs-brand/releases/latest/download/rfs-brand.zip |
| Developer starter | [rfs-developer.zip](https://real-fruit-snacks.github.io/rfs-brand/assets/rfs-developer.zip) |
| Editor settings | [rfs-editor.json](assets/rfs-editor.json) |
| Film captions and recording credits | [rfs-captions.zip](https://real-fruit-snacks.github.io/rfs-brand/assets/rfs-captions.zip) |
| HD and 4K films, artwork and wallpapers | [Choose a scene](https://real-fruit-snacks.github.io/rfs-brand/#library) |
| Artwork and cover files | [rfs-artwork.zip](https://real-fruit-snacks.github.io/rfs-brand/assets/rfs-artwork.zip) |
| Icon drawings and motion examples | [rfs-icons.zip](https://real-fruit-snacks.github.io/rfs-brand/assets/rfs-icons.zip) |
| CSS variables | https://github.com/Real-Fruit-Snacks/rfs-brand/releases/latest/download/rfs.css |
| Component kit CSS | https://github.com/Real-Fruit-Snacks/rfs-brand/releases/latest/download/rfs-components.css |
| Motion controller JS | https://real-fruit-snacks.github.io/rfs-brand/assets/rfs-motion.js |
| Icon sprite (60 SVGs) | https://github.com/Real-Fruit-Snacks/rfs-brand/releases/latest/download/rfs-icons.svg |
| Design tokens (JSON) | https://github.com/Real-Fruit-Snacks/rfs-brand/releases/latest/download/rfs.tokens.json |
| W3C DTCG tokens | https://real-fruit-snacks.github.io/rfs-brand/assets/rfs.dtcg.json |
| Tailwind CSS v4 `@theme` | https://real-fruit-snacks.github.io/rfs-brand/assets/rfs-tailwind.css |
| TypeScript tokens | https://real-fruit-snacks.github.io/rfs-brand/assets/rfs-tokens.ts |
| Agent brand rules | https://github.com/Real-Fruit-Snacks/rfs-brand/releases/latest/download/BRAND-RULES.md |
| Hosted agent index (`llms.txt`) | https://real-fruit-snacks.github.io/rfs-brand/llms.txt |

```powershell
curl.exe -LO https://github.com/Real-Fruit-Snacks/rfs-brand/releases/latest/download/rfs-brand.zip
npx skills add Real-Fruit-Snacks/rfs-brand
```

## Keeping controls in place

Load `rfs.css`, then `rfs-components.css`. Load `rfs-motion.js` before calling the helper below.

Keep repeated actions in place. At a fixed viewport, text size and theme, switching tabs, stepping through items or changing status must keep each shared control and its frame in the same position, size and shape. Reserve room for the longest wrapped copy. Keep every line readable. Let the layout reflow when the available space or type size changes.

For short panels, place the alternatives in one grid cell. The hidden panel still sizes the row. Its controls stay out of the tab order. When a panel uses flex or grid, set `--rfs-panel-display` on it to match. Update the active tab and the associated `hidden` attributes together.

```html
<div class="rfs-panel-stack">
  <section id="saved">Saved to Downloads.</section>
  <section id="retry" hidden>Choose a writable folder and try again.</section>
</div>
```

Use a separate text span for a button with an icon. Pass the span to `reserveLabel` once and write to the returned element. Keep the icon slot in every state. Measure the actual strings, including status prefixes. On some platforms, rounding a character width in `ch` leaves the longest label a few pixels short.

```js
const label = RFS.reserveLabel(button.querySelector("span"), "Copying", "Copied", "Copy failed")
label.textContent = "Copying"
```

For an unusually long listing, use `.rfs-reading-area` with `tabindex="0"`, `role="region"` and a descriptive `aria-label`. Set `--rfs-reading-height` to suit the content and available height. Keep primary actions outside that region. Use a common frame with `object-fit: contain` for images with different proportions.

Test short, long, empty, loading, success and error states using keyboard and pointer. Measure corners and bounding boxes relative to the viewport through each transition, including any scroll offset. Repeat in both themes at phone and desktop widths, up to 200% text, with and without motion. Check every line for clipping and every focus target for visibility. An explicit request to open a disclosure can expand the page.

## Preview and download artwork

Check the flock at presentation size and at full resolution. Keep necks, bodies and both wings readable, vary the wingbeats and leave clear space around every silhouette. Check the whole flight for clipped tips, collisions, sudden jumps and a visible loop seam. Omit the flock when a crop cannot show it clearly.

From a checkout with Python 3.11 or newer, run `python -m http.server 8263 --bind 127.0.0.1 --directory docs --protocol HTTP/1.1` and open [the manual](http://127.0.0.1:8263/). The local server lets the browser load the SVG sprite. Press `/` to search, use the arrow keys to select a section, and press Enter to jump to it. Escape closes search.

[Chapter 01](index.html#identity) opens on the Afterglow portrait used in the header and on the handbook. The preview shows the circular crop. Both downloads retain the full square. Choose a variant and a background to download the SVG or PNG. The [Sunrise ZIP](https://real-fruit-snacks.github.io/rfs-brand/assets/identity/rfs-sunrise.zip) contains all six variants for both backgrounds in both formats. The preview grid stays out of the exported artwork.

[Lockups & spacing](index.html#lockup) shows the logo in an 800 px header or cover and the Afterglow portrait in a 1024 px profile. Enter a width from 32 to 480 px. The diagram shows the actual size when the full range fits. On smaller screens it keeps a fixed scale for the selected layout, so doubling the width doubles the size on screen. Clear space rounds up to whole pixels. Profile shows the square upload beside its circular crop and offers the 512 px PNG. Header and cover downloads provide the SVG without guides or external spacing.

[App icons & favicons](index.html#app-icons) shows eight example symbols. Switch between dark and light, toggle the 44 × 44 drawing guide, and compare the exported PNGs at 16, 32, and 48 px. Pin the tabs to compare silhouettes without titles. Construction separates the layers. Install shows files and links for the current theme. Open in generator transfers the product and theme to the local exporter.

[Voice & examples](index.html#voice) compares six messages with their rewrites. Select a context and choose **Copy example** to copy the RFS version. **Check a draft** looks for common vague or promotional phrases, emoji, and exclamation marks. The check runs in your browser. The manual never sends or stores your draft. Review the facts and tone yourself.

[Naming rules](index.html#naming) checks a proposed repository name and description locally. Edit either field to update the preview and copy the repository path or the matching Markdown, TOML, and JSON snippets. Merge the fields into your existing files. The preview illustrates how the text reads with RFS artwork. It does not check GitHub availability or render the final repository cover.

[Color palette](index.html#palette) compares all 29 color tokens across dark and light themes. Search by name, use, or hex. Select a token name to copy a CSS reference such as `var(--rfs-steel-ink)`. Select a swatch to copy the value. The divider uses transparency in CSS and solid colors in JSON. Download [both files together](https://real-fruit-snacks.github.io/rfs-brand/assets/rfs-tokens.zip) or open [rfs.css](assets/rfs.css) and [rfs.tokens.json](assets/rfs.tokens.json) individually. Running `python tools/make-tokens.py` rebuilds the ZIP.

[WCAG contrast matrix](index.html#contrast) compares the same pair in dark and light mode. Choose a use and a surface, then select a row or step through the pairs with the arrows. Button labels use the fill for each state. Copy CSS gives you the two color declarations for the selection. Check both results before using them.

Export CSV saves all 222 checks. Grades use the unrounded ratio. For the translucent divider, the export shows the resulting color over each surface. The fixed Steel and Beacon colors and the divider are included to show where they fall short. Use the ink tokens for text and `--rfs-line-strong` for control borders.

[Data visualization](index.html#dataviz) uses seven days of sample file counts. Lines shows the week, Bars compares the six counts for a day, and Table shows the underlying numbers. “Last week” is the number of files imported on the same weekday one week earlier.

Select Dark or Light to preview a chart without changing the rest of the manual. Grayscale lets you check the markers and labels. Chart SVG exports the current plot at 1,000 pixels wide, including the selected theme and grayscale setting. Data CSV always includes the full week. The series swatches copy the original CSS references and theme colors, even during a grayscale check.

[Lighting cues](index.html#cyclorama) previews six backgrounds. Select a cue below the preview or use the arrow keys to move between cues. **Cover** shows the cue with the RFS landscape and title. **Gradient** shows the background alone. Changing a cue keeps the rest of the manual in its current theme. The JSON and TypeScript entries pair each stop with its position in percent, the angle in degrees and the interpolation space. Use `var(--rfs-lx-263)` for Beacon Horizon in CSS.

Select a stop to copy its hex value or **Copy CSS** for the selected `background-image` declaration. **All cues · CSS** downloads six classes in `rfs-lighting-cues.css`. Load the stylesheet and use a class such as `rfs-lx-263` on a cover or header. Both exports contain only gradients. All six use a 125° angle and Oklab interpolation. The middle stop position is shown with each cue.

[Type specimens](index.html#type-specimen) shows one phrase in seven styles. Leave **Sample text** empty to see the original examples. The displayed sizes are CSS pixels at the current window width. **Copy CSS** keeps the responsive sizing for Display and Headline and includes the full font stack for each style.

Extract [Fonts · ZIP](https://real-fruit-snacks.github.io/rfs-brand/assets/rfs-fonts.zip) with the `fonts` folder next to `rfs-fonts.css`. Load that stylesheet before applying the copied declarations. The archive includes the Latin and Latin Extended WOFF2 files for all three families and their license.

[Spacing & radii](index.html#spacing) shows the nine steps from 4 to 96 CSS pixels. Choose a step with the pointer or arrow keys. **Guides** toggles the grid and measurement without moving the cards. Each card downloads the landscape it shows. **Copy CSS** gives you a `gap` declaration for a grid or flex container with the exact pixel value as a fallback.

Copy a corner radius below the preview for badges (4 px), controls (6 px), panels (10 px), or a square RFS tile (21.875% of its width). The [token download](https://real-fruit-snacks.github.io/rfs-brand/assets/rfs-tokens.zip) includes the CSS and JSON files.

[Highlights & underlines](index.html#highlights) previews six inline styles. Edit the sample words or choose a section for a link. Each style keeps its edits until you reload the page. **Select text** shows the browser’s selection color. **Copy HTML** copies just the styled element. Link examples point to sections in this manual, so change the destination when using them elsewhere.

Expand **View badge and callout HTML** to copy the five badges and four messages together. The two dividers and the quotation have individual copy buttons. Extract [Text styles · ZIP](https://real-fruit-snacks.github.io/rfs-brand/assets/rfs-text-styles.zip), keep the `fonts` folder beside the stylesheets, and load `rfs.css`, `rfs-components.css`, then `rfs-fonts.css`. Running `python tools/make-tokens.py` rebuilds the token, font, and text style downloads.

[24×24 icon grid](index.html#icon-grid-blueprint) shows how each of the 60 RFS icons is drawn. Choose **Grid** to inspect the stroke and two-unit margin. **Keylines** shows the center of each stroke in orange against circular, square, and rectangular guides.

In **Tap target**, select a 16, 20, 24, or 32 px sample to see how it fits inside a 44 px button. The drawing is enlarged. The four samples are actual size. **Drawing · SVG** saves the selected view with its guides and current theme colors. For the icon alone, use the [icon browser](index.html#icon-browser).

In the [icon browser](index.html#icon-browser), search by name or tag and filter by category. Select a tile or use the arrow keys to play its motion at actual size and at 4×. **Play motion** repeats it. **Play page** runs the visible icons in sequence. **0.25×** slows both previews and updates the duration shown below the icon.

**Copy SVG** and **Save SVG** give you the same static drawing at the selected size and color in the current theme. **Copy HTML** uses the kit’s theme-aware classes. Choose **Sprite** to reference `assets/rfs-icons.svg` in the starter or **Motion button** for a working button with inline paths. Horizon includes its gradient inline. Set the button’s accessible label to describe its action when you use it in a product.

Open the [motion sheet](assets/icon-motion.html) to try all 60 icons. For an offline copy, extract the [icon kit](https://real-fruit-snacks.github.io/rfs-brand/assets/rfs-icons.zip) and open `icon-motion.html` in the extracted folder. **Play all** runs each row in order. Try the lock twice, the faders three times, or the settings gear six times to see a complete cycle.

Use the SVG files in `icons/` for still artwork. For interactive controls, load `rfs.css` before `rfs-components.css` and include `rfs-motion.js`. Copy the button example with its inline paths. The sprite works for static examples. With reduced motion enabled, state changes are immediate and the sequence controls are hidden.

Edit the drawings in `tools/make-icons.py` and the timing in `brand/tokens/rfs-motion.js`. Run `python tools/make-icons.py`, then `python tools/make-tokens.py` to rebuild the manual and kit. Run `python tools/verify-brand.py` to compare the generated files.

[Controls & radios](index.html#controls) lets you try seven types of control. **Copy HTML** includes the selected style, value and disabled state. Use the developer starter or extract the [controls kit](https://real-fruit-snacks.github.io/rfs-brand/assets/rfs-controls.zip) into `assets/` beside your HTML. For standalone icons, put the sprite in the same folder. From `assets/`, load `rfs.css`, `rfs-components.css` and `rfs-fonts.css` in order, then load `rfs-motion.js` with `defer`. Serve the directory locally so the SVG sprite can load.

The examples export the controls. Your app supplies the preview content and handles actions such as filtering results on `change`, confirming a download on `rfs:armed-confirm`, or reading a dialog’s return value on `close`. The removal example hides only the temporary sample.

[Progress indicators](index.html#loaders) compares the same export on three native progress elements and a 20-cell ladder. Run the demo, pause it or move the slider. Choose **Unknown** to omit the numeric value. Select an indicator to copy the corresponding HTML. For a slider, put `data-rfs-live-scrub="true"` on the parent so fills stay in sync. With reduced motion, choose a percentage manually or use the static working state.

For a native `<progress>` element, set `max` to the total count. For example, `value="100" max="200"` and `value="0.5"` both show half complete. The default maximum is 1. Omit `value` to show an unknown total.

[App shell](index.html#app-primitives) demonstrates a fixed header and scrollable file list. Switch to the 375 px preview or expose the touch targets. The links download real artwork. The example in the manual is contained inside a panel. Apply the copied shell to the body of a full page.

[Dialogs & states](index.html#dialogs) uses a temporary row for destructive actions. The status buttons show sample notifications. The Actions menu copies the repository URL or downloads the cover. **Retry preview** loads local artwork. The HTML examples show structure. Connect the actions and notification timing to your own app.

[Easing curves](index.html#easing) samples the browser’s actual CSS easing functions, including the detent’s overshoot. Drag the time control to compare positions. [Duration](index.html#durations) compares five durations with a shared clock. The tile tracks elapsed time along the selected bar. The CSS example pairs that duration with the chosen easing curve. Copy the transition and change the selector and property for your interface. Quarter speed applies only to playback.

[Motion patterns](index.html#patterns) groups 12 examples by use. Select a scene, pause it or drag the playhead. The theme change stays inside the preview. Use **Start**, **Midpoint** and **Finish** to inspect a state directly, including with reduced motion enabled.

[Film studies](index.html#film-studies) uses three stops per clip. Follow the Moon through Totality, compare cloud depth in Stormfront and watch the sequence of events in Skyfall. Press Play or choose a frame to load a silent preview.

[Composition](index.html#composition) frames Dawn, Steel and Day across wide, square and phone layouts. Use the guides to keep the light and its reflection clear. The WebP download keeps the original 16∶9 frame.

[Films and wallpapers](index.html#library) has 12 scenes. Choose Artwork for an unlettered PNG, Desktop for a darker left edge or Film for a silent preview with separate HD and 4K stereo downloads. The crop and extra shading only change the example. Skyfall also includes a Splash still. See [captions and recording credits](LANDSCAPES.md).

[From a cover to a tab](index.html#afterglow) compares a named social card, the Afterglow profile picture and the letterless 16 px valley.

[GitHub profile picture](index.html#profile-picture) shows the square upload and the circular crop at profile and comment sizes. Download the [512 px PNG](assets/rfs-avatar-dark-512.png) and keep the entire square when uploading it to Real-Fruit-Snacks. Dark and Light switch the preview background. GitHub uses the same picture in both themes.

[Landscape & banners](index.html#assets) previews the still banner, one-time sunrise and Afterglow landscape. Its dark and light controls change the artwork separately from the manual. Afterglow starts still. Select Play to run its 18-second loop.

[Download artwork](index.html#art-downloads) offers dark and light landscapes, banners, social cards and headers. The landscape SVG has no lettering. The banner SVG spells out Real-Fruit-Snacks beside the valley. [All artwork](https://real-fruit-snacks.github.io/rfs-brand/assets/rfs-artwork.zip) also includes the profile SVG and 256, 512 and 1024 px PNGs, cover files and source configurations.

[Repository covers](index.html#covers) compares Afterglow, Photo, Flow, Terminal, Orbit and Contour designs for README, still and social exports. Show guides outlines the title column and the social crop. The cover generator loads make-afterglow.py from the same tools folder for Flow, Terminal, Orbit and Contour. **400 px preview** caps the displayed width and reports the measured size. Downloads keep their original dimensions.

[Downloads & setup](index.html#setup) includes the [local developer kit](https://real-fruit-snacks.github.io/rfs-brand/assets/rfs-developer.zip). [Preview Theme check](starter.html) in dark or light mode and choose **Check files** to verify two local stylesheets, the SVG sprite and the Afterglow and Stillwater images. Stop interrupts the check. Retry checks all five again. Back keeps the last report in the tab. Clear results asks for confirmation and leaves the files untouched. To run the same example locally, extract the kit, open a terminal in the folder containing `index.html`, run `python -m http.server 8264 --bind 127.0.0.1 --protocol HTTP/1.1` and visit http://127.0.0.1:8264/. Replace the sample title, then extract the [favicon generator](index.html#favicons) ZIP beside `index.html` to replace the example artwork and manifest. For an existing page, switch to **Existing site** and use the supplied head snippet. Published release commands are separate.

Select **Artwork** for the three 1920 × 1080 WebP stills, the cover and banner archive or the English caption files. The developer kit includes the three stills in `assets/landscapes/`. See [Afterglow in products](../skills/rfs-brand/references/afterglow.md) for responsive welcome screens and About dialogs. Choose **Token exports** to download the CSS, JSON, TypeScript or optional editor settings separately.

[Syntax & Mermaid](index.html#syntax) lets you compare code, a diff or the diagram in either theme. Copy the Mermaid source including its theme settings. The source uses the same direction as the preview, left to right on wide screens and top to bottom in narrow layouts. The manual uses a local diagram and ships no Mermaid runtime.

[Terminal & NO_COLOR](index.html#terminal) shows success, runtime and usage transcripts with or without color. Copy the plain output or expand the TOML example for a cover panel. The four native examples show color constants.

[Templates & audit](index.html#standards) has a temporary checklist and an editable verifier command. Extract the developer kit beside the target repository. Run `python skills/rfs-brand/scripts/verify-brand.py --repo ../my-tool` from the extracted kit after replacing my-tool with the target folder. Add `--json` to capture a machine-readable result.

## Editor colors

1. Install the Cyclorama themes from [RFS Themes](https://github.com/Real-Fruit-Snacks/rfs-themes). Choose Cyclorama Dawn, Cyclorama Steel or Cyclorama Day.
2. Open [Editor colors](index.html#editor-colors) and select the matching palette. Try **Diff search** to see a match over a highlighted line and word. Copy its JSON or [download all three](assets/rfs-editor.json).
3. In VS Code, open **Preferences: Open User Settings (JSON)**. If you already have `workbench.colorCustomizations`, merge only the bracketed theme entries into that object. Keep a copy of any values you replace. Save and try a selection, search and diff. Restore your former values to undo the change.

The [theme color reference](https://code.visualstudio.com/api/references/theme-color) describes the supported keys. This download contains color overrides only. `tools/editor-syntax.json` records the 31 named foregrounds in each 3.1.0 Cyclorama theme from [RFS Themes](https://github.com/Real-Fruit-Snacks/rfs-themes/tree/d393910839caaec77d6f49c86291f5e5217e2291/apps/vscode/themes). Running `python tools/make-tokens.py` checks each foreground against 18 fills, including search and inactive selections over inserted and removed text, and regenerates the examples. The calculations cover these samples. Other extensions, editor hosts and user settings can change rendering.

## Favicons

To rebuild icons offline, extract the [developer kit](https://real-fruit-snacks.github.io/rfs-brand/assets/rfs-developer.zip). From its root, use the sample `icon.svg` or your own product drawing. With Python 3.11+, Pillow and resvg-py installed, run the following command. It writes nine web files to `build/web/` and the desktop icon to `build/app.ico`.

```sh
python skills/rfs-brand/scripts/make-app-icon.py --svg icon.svg --out build/web --favicon-pngs --desktop-ico build/app.ico
```

Use the [favicon generator](index.html#favicons) for a product. Start from a product drawing, choose a library symbol or open a transparent PNG, enter the app name, and check the 16 px preview. The browser builds the download locally. Keep each product’s own silhouette so its tab is recognizable alongside the other apps.

For an organization site, use the [Sunrise web icons](https://real-fruit-snacks.github.io/rfs-brand/assets/rfs-favicons.zip). The manual uses this set. Keep each site's manifest name, start URL, scope, and other app settings when replacing its icons. Check the tab, home screen, and maskable preview before release. The bundle contains a sample head fragment for relative URLs.

The mark generator also runs `tools/make-favicons.py` to update `brand/web/`, `docs/assets/`, and the web icon ZIP. Run `python tools/make-tokens.py` last to include the updated SVG in the standalone icon browser.

## Regenerating Assets

Run `python tools/check-manual.py` after changes to check the outline, numbering, local links, icon files, and ZIP contents. It uses the standard library and works offline.

Edit the Sunrise geometry in `tools/make-identity.py`. Run `python tools/make-marks.py` to build the preview files, logo ZIP, marks, lockups and web icons from the same drawings.

Edit [the profile SVG](../brand/social/rfs-avatar-dark.svg) to change the portrait. Keep its letter paths and bar identical to Sunrise. Run `python tools/make-avatar.py` to regenerate the PNGs, website copies and vector inlay in `handbook.svg`. Run `python tools/make-cover.py docs/assets/cover.toml` to refresh the README and social artwork. Then run `python tools/make-art-kit.py` and `python tools/check-manual.py` to rebuild and verify the download.

Run `python tools/make-product-examples.py` after editing `#product-symbols` in `docs/index.html` or its `data-dark` and `data-light` palettes. It runs the existing `tools/make-app-icon.py` for each example in both themes and writes only to `docs/assets/identity/products/`.

Edit `tools/make-afterglow.py` to change the lake, sun and ridges. Run it to build both 1600 × 800 stills and the ambient SVGs. Run `python tools/make-org-art.py` to compose the centered landscapes, banners, social cards and the two cover drawings from that same geometry. The lighting previews and fader use the same Afterglow stills. The plain Gradient view isolates the CSS stops.

For local cover generation, extract the full release or use this checkout. The artwork ZIP supplies images and TOML files. With Python 3.11+, fonttools, brotli and resvg-py installed, run `python tools/make-cover.py docs/assets/sample-flow.toml --out build/sample-flow` in the folder containing `tools/` to produce six files.

For [Photo](assets/sample-photo-dawn.toml), set `kind = "photo"` under `[panel]`. Choose `light = "dawn"` for Afterglow, [`"steel"`](assets/sample-photo-steel.toml) for Stillwater or [`"day"`](assets/sample-photo-day.toml) for Alpine Day. The lighting stays the same when you switch the text background. The generator embeds the selected WebP from `docs/assets/landscapes/` in the SVG. Share the PNG with viewers that cannot display embedded images. The dashed orange guide tracks the light down to the water and stays out of exports.

Photo, Flow, Terminal, Orbit and Contour have dedicated 1280 × 640 social cards with larger text. In [Flow](assets/sample-flow.toml), set `social` on an input, tool or output to shorten its label on the card. In [Terminal](assets/sample-terminal.toml), place a real command and its first relevant output line together. The README can show a longer excerpt. Select **Show guides** to see the title column for the chosen format. Check both themes at 400 px and phone width before publishing.

Keep [handbook.svg](assets/handbook.svg) beside [cover.toml](assets/cover.toml) and run `python tools/make-cover.py docs/assets/cover.toml` to rebuild the manual’s README and social preview. For the lake without the handbook, set `file = "cover-art.svg"` and `file_light = "cover-art-light.svg"` in `[panel]`. Both landscapes are in the [artwork ZIP](https://real-fruit-snacks.github.io/rfs-brand/assets/rfs-artwork.zip).

The generators use Python 3.11+ with `fonttools`, `brotli`, `resvg-py` and `pillow`. Every SVG outlines its glyphs from the self-hosted `.woff2` variable fonts in `tools/fonts/`, so assets render identically on GitHub, browsers, and image viewers with zero font dependencies.

```powershell
python -m pip install fonttools brotli resvg-py pillow
python tools/make-all.py
python tools/check-manual.py
python tools/verify-brand.py
python tools/verify-brand.py --repo ../<target-repo> --json
```

`make-all.py` runs the nine generators one after another. While you work on one drawing, run only its own generator, such as `python tools/make-icons.py`.

After changing a stylesheet, token, template or skill file, `python tools/make-downloads.py` rebuilds every ZIP the manual links to without drawing the artwork again. A ZIP that already holds the same files keeps its bytes. The [Pages workflow](../.github/workflows/pages.yml) runs the same command before it publishes the site.

The 12 silent film previews are listed with their hashes in [film-previews.json](../tools/film-previews.json). `python tools/get-previews.py` checks them and downloads any that are missing. For a new render, run `python tools/get-previews.py --refresh film-previews-N` with the next number and upload the MP4s to a release with that tag. Keep that release off **Latest**, since the download links use the latest release.

## Matching a release to the manual

The manual lists its own version and kit date. The latest GitHub release can be older. Compare files from the same revision. A release keeps its original downloads when the manual changes.

For the full check, run these commands in a clean Python 3.13 environment from the repository root. The preview check uses `ffprobe` from FFmpeg. The browser check uses two temporary loopback servers. It opens the manual and the extracted developer kit at phone and desktop widths.

```sh
python -m pip install -r tools/requirements.txt
python -m playwright install chromium --only-shell
python tools/get-previews.py
python tools/make-downloads.py --missing
python -m unittest discover -s tools -p "test_*.py"
python tools/landscapes.py --inspect
python tools/check-browser.py
```

The release starts from a clean, reviewed commit. For v3.3.2, put the 24 original MP4 files and 26 PNGs listed in `docs/assets/landscape-data.js` in a separate folder called `media` beside the checkout. Keep the original files out of Git. Install NumPy for full-resolution contrast checks. The full check also uses `ffmpeg` to compare the audio in the two editions.

```sh
python -m pip install numpy
python tools/landscapes.py --media ../media --inspect
python tools/make-downloads.py --missing --kit ../rfs-brand-v3.3.2.zip
python tools/check-release.py --prepare --media ../media ../rfs-brand-v3.3.2.zip ../downloads-v3.3.2
```

The `--kit` command archives `HEAD` with any ZIP or film preview that Git does not track. It stops if a tracked file has uncommitted changes. The last command creates a fresh folder with the full source ZIP, 14 individual kit files, 50 originals and `SHA256SUMS`. It refuses to overwrite an existing folder. With `--kit-only` in place of `--media ../media`, the command checks just the source package and its individual kit files. This smaller folder is for testing and lacks the release media.

Before publishing, require passing checks on the candidate and its matching tag. Upload the 66 files to a draft release, check the uploaded digests, then publish as Real-Fruit-Snacks. The release workflow verifies the public downloads separately. A tag alone does not publish a release.

To check a published release, check out the tag and build the same archive. Download all 66 assets into an empty folder and run `python tools/check-release.py ../rfs-brand-v3.3.2.zip ../downloads-v3.3.2`. The verifier compares the source archive entry by entry, compares the files inside each nested ZIP, checks the standalone files against the tagged versions and verifies every media size and SHA-256 digest. The release checksum file covers all 65 other downloads.

## Repository overhaul

Use the [full checklist](../skills/rfs-brand/references/repository-overhaul.md) with the installed RFS skill. A single request can start or resume the work.

> Use $rfs-brand to overhaul screen-mark. Work through every applicable check, including the app. Fix and retest issues, record evidence and finish the local review.

Replace the name with the target checkout. For a rollout, specify whether to publish the repository and Pages or to also release builds after checks pass. The agent handles the design, implementation and verification. The runner only tracks work and performs read-only checks.

From the brand checkout or extracted developer kit, run these commands with Python 3 and Git. Use the first command to start or resume. The last command checks the evidence and returns a nonzero status until the scope is complete.

```sh
python skills/rfs-brand/scripts/overhaul.py --repo ../screen-mark
python skills/rfs-brand/scripts/overhaul.py --repo ../screen-mark --preview --github
python skills/rfs-brand/scripts/overhaul.py --repo ../screen-mark --check
```

| Scope | Coverage |
|---|---|
| `local` | Product, identity, site, docs, metadata preparation, local checks and final report |
| `publish` | Local work plus GitHub author, repository settings, Pages and live verification |
| `release` | Publishing plus packaging, upgrades, update manifests and public downloads |

Choose `--scope publish` or `--scope release` for the corresponding approved work. Scope persists. Extending it reopens A01 and any completed publishing or final checks. In the browser, checks sync across tabs for the same folder. A01 and groups H, I and J are separate for each scope. Older checklists keep their shared progress and require a fresh scope decision. **Save progress** exports only the current scope as Markdown. Use `--record ID pass "evidence"` once per observation, `na` for an absent surface, `blocked` for missing access or untested behavior, or `open` for a regression. Several records can share a command. Save supporting material locally using synthetic data.

The runner keeps `rfs-overhaul/state.json`, an editable `inventory.md` for evidence and generated reports under the checkout's Git directory, outside the files you commit. Open `review.md` for progress and `public-files.md` for the full Git index, identical files, staged removals and untracked candidates. Filename flags suggest where to look first. Record decisions and exceptions in `inventory.md`. Review Pages and distribution files separately. The runner never removes files or changes the index.

The terminal names the next open check. Run `--new` to archive progress before starting over. Index changes reopen the public file check. Changes to the checkout or inventory after sign-off reopen the final checks. Revisit affected items after each fix and rerun the checks. Use `--preview` to inspect without writing and `--json` to print the record. The GitHub CLI is needed for `--github` and final checks of published work.

The verifier blocks tracked or unignored `AGENTS.md` and `AGENTS.override.md` files, including nested copies. Keep each local copy, ignore it and use `git rm --cached -- <path>` if it was already tracked. Move useful public instructions to contributor docs and repair any links. For publish and release reviews, `--check` compares the GitHub default branch’s full tree with the reviewed commit.

## Starting a New Repo

1. Copy [`templates/repo/README.md`](../templates/repo/README.md), keep `README.md` at 40–60 lines, move deeper reference material into `docs/*.md`, and remove HTML comments.
2. The [shared security policy, issue forms and PR template](https://github.com/Real-Fruit-Snacks/.github) apply to every repository without its own. Copy [`SECURITY.md`](../templates/repo/SECURITY.md) only to add a scope, and keep its contact route and reply time. Copy the issue forms only to ask something specific to the project. One form of its own turns off all the shared ones, so copy `config.yml` too. Add `AGENTS.md` and `AGENTS.override.md` to `.gitignore` before copying the [local example](../templates/repo/AGENTS.example.md). Put shared instructions in `CONTRIBUTING.md`.
3. Check off [`templates/repo/SETTINGS-CHECKLIST.md`](../templates/repo/SETTINGS-CHECKLIST.md) (including disabling GitHub Wiki).
4. Copy [`templates/repo/cover.toml`](../templates/repo/cover.toml) to `<repo>/docs/assets/cover.toml`, run `python tools/make-cover.py ../<repo>/docs/assets/cover.toml`, commit `cover-*`, and upload `social-dark.png` in GitHub Settings -> Social preview.
