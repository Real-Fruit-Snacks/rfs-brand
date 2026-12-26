# rfs-brand

RFS brand manual, artwork and favicon generator

<a href="https://real-fruit-snacks.github.io/rfs-brand/">
  <picture>
    <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="docs/assets/cover-dark.png">
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/assets/cover-light.png">
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/cover-dark.svg">
    <img alt="RFS Brand. The Afterglow portrait in a brass setting on a clothbound manual, with an orange pencil above the lake." src="docs/assets/cover-light.svg" width="100%">
  </picture>
</a>

[Open the manual](https://real-fruit-snacks.github.io/rfs-brand/) · [Make a favicon](https://real-fruit-snacks.github.io/rfs-brand/#favicons) · [Download the release](https://github.com/Real-Fruit-Snacks/rfs-brand/releases/latest)

## Start a project

- [Choose a mark](https://real-fruit-snacks.github.io/rfs-brand/#identity) for an RFS page or draw a distinct icon for an app.
- [Build an icon set](https://real-fruit-snacks.github.io/rfs-brand/#favicons) from a symbol or transparent PNG. Files stay on your device.
- [Choose a cover](https://real-fruit-snacks.github.io/rfs-brand/#covers) and save it as a README image or a social card.
- [Browse the Afterglow collection](https://real-fruit-snacks.github.io/rfs-brand/#library) for 12 short films and 4K artwork and desktop wallpapers.
- [Try the developer kit](https://real-fruit-snacks.github.io/rfs-brand/#setup) with local fonts, 60 animated icons, components and design tokens.

## Run the manual locally

Download and extract [rfs-brand.zip](https://github.com/Real-Fruit-Snacks/rfs-brand/releases/latest/download/rfs-brand.zip) or clone this repository.
With Python 3.11 or newer, run this command from the folder containing `docs/`.

```powershell
python -m http.server 8263 --bind 127.0.0.1 --directory docs --protocol HTTP/1.1
```

Open [the local manual](http://127.0.0.1:8263/). Press `/` to search all eight chapters.
In a clone, [build the ZIP downloads](docs/USAGE.md#regenerating-assets) if a link in the manual is missing its file.

## Reference

[Editor colors](https://real-fruit-snacks.github.io/rfs-brand/#editor-colors) · [Motion studies](https://real-fruit-snacks.github.io/rfs-brand/#film-studies) · [Artwork and audio credits](docs/LANDSCAPES.md)

[Run a repository overhaul](docs/USAGE.md#repository-overhaul) · [Review the full checklist](skills/rfs-brand/references/repository-overhaul.md)

[Setup and generators](docs/USAGE.md) · [Design system](docs/DESIGN.md) · [Brand guide](BRAND.md) · [Agent skill](skills/rfs-brand/SKILL.md) · [Brand rules](brand/BRAND-RULES.md)

See the [changelog](CHANGELOG.md) for migration notes or [report an issue](https://github.com/Real-Fruit-Snacks/rfs-brand/issues).

## License

Everything here is under the [MIT license](LICENSE), artwork included. The three bundled typefaces use the [SIL Open Font License](tools/fonts/OFL.txt).
The field recordings in the films belong to the [people and parks credited](docs/LANDSCAPES.md#field-recordings).
The RFS name and mark are reserved for Real-Fruit-Snacks.
