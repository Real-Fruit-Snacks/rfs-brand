# Afterglow in products

Choose the asset that serves the task. The illustrated valley is the RFS signature. Photographic scenes are generated stills of the same place. The films simulate movement and sound. Describe them as artwork.

## Frame a still

The developer kit includes three 1920 × 1080 WebP files under `assets/landscapes/`. The subject position is the horizontal center of the light and its reflection.

| Light | File | Subject position | Suggested use |
| --- | --- | --- | --- |
| Dawn | `afterglow.webp` | 55.9% | Introductions and project covers |
| Steel | `stillwater.webp` | 60.2% | Quiet welcome screens and About dialogs |
| Day | `alpine-day.webp` | 63% | Documentation and guides |

Use [Composition](https://real-fruit-snacks.github.io/rfs-brand/#composition) to check wide, square and phone crops. Treat the subject position as a starting point. Inspect the entire bird, the ridgeline and the reflection at each destination size. Keep text on a separate surface. Test the image with both dark and light UI.

## Introduce an application

Load `rfs.css`, then `rfs-components.css`, local fonts and the motion helper. Keep an existing product's main action, keyboard order and permissions intact. Use real actions and the product's own symbol. The organization portrait belongs on the RFS account and manual.

```html
<section class="rfs-welcome" aria-labelledby="welcome-title">
  <div class="rfs-welcome-copy">
    <h1 id="welcome-title">Project files</h1>
    <p>Choose a local file to preview it.</p>
    <label for="project">Open a file</label>
    <input id="project" type="file">
  </div>
  <img class="rfs-welcome-art" src="assets/landscapes/stillwater.webp"
       style="--rfs-subject: 60.2%" width="1920" height="1080" alt="">
</section>
```

Use `.rfs-about-art` above version information in an About dialog. Keep file lists, charts, editors, input fields and dialogs that require a decision on solid surfaces. Verify the narrow layout with the artwork absent. The primary action and heading must remain available.

## Check contrast in context

- Pair web selection tokens `--rfs-selection` and `--rfs-on-selection`. For an editor that preserves syntax colors, use the [editor preview](https://real-fruit-snacks.github.io/rfs-brand/#editor-colors) and merge only the chosen theme's keys from `assets/rfs-editor.json`. Preserve unrelated settings. Check inactive selections, search inside diffs, caret, focus and high contrast.
- [Desktop wallpaper measurements](https://real-fruit-snacks.github.io/rfs-brand/#library) apply to the tested left strip, crop and label color. A changed crop, overlay or label position requires a new check. Use a solid backing where the interface cannot guarantee contrast.

## Check motion and media

- Review the start, midpoint and final frame. Track one subject across cuts or layers. At a crossing, check whether it belongs in front of or behind each layer. Verify that changes to the environment follow their cause.
- Use [Motion studies](https://real-fruit-snacks.github.io/rfs-brand/#film-studies) to compare the eclipse path, cloud depth and impact timing. Then test the real interaction at normal speed, after interruption and after replay.
- Prefer a static introduction in an app. For a film player, wait for an explicit action before fetching video, keep previews silent, expose pause and seeking and stop hidden playback. Place flash and sound notices before playback. Keep captions and credits with the work. Use a still under reduced motion and allow manual inspection.
- Keep the large 4K downloads separate from application bundles. The full collection includes [credits and usage notes](https://github.com/Real-Fruit-Snacks/rfs-brand/blob/main/docs/LANDSCAPES.md).

## Export a cover

In the full source kit, copy a `docs/assets/sample-photo-*.toml` and change its project name and summary. Use `kind = "photo"` and set `light` to `"dawn"`, `"steel"` or `"day"` under `[panel]`. Run the generator from the source root with Python 3.11+, fonttools, brotli and resvg-py.

```sh
python tools/make-cover.py docs/assets/sample-photo-dawn.toml --out build/dawn
```

Check all six files. The README frame is 1200 × 560 with a 480 px title column. The photographic social card is 1280 × 640 with a 630 px title column. Compare them at 335 and 400 px. Keep a PNG fallback for embedded SVGs in reduced motion and for viewers without WebP support. Check the public rendering after publishing.
