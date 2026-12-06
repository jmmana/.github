<div align="center">

<img alt="WarlockCode" src="assets/logo-face-132.png" height="96">

### The standard behind every jmmana repository

One place for the rules, the drawing code and the shared assets. Each repository shows **its own**
live downloads, its own chart and the same author strip.

</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/preview-dark.png">
  <img alt="A README header and footer drawn by the showcase action" src="docs/preview-light.png">
</picture>

## What is here

| Path | What it is |
|---|---|
| [STANDARD.md](STANDARD.md) | The rules: README order, sources, visual rules, how to adopt and how to change them. |
| [showcase/](showcase/) | The composite action and its stdlib-only Python: counts, history, cards, chart, author strip. |
| [showcase/author.toml](showcase/author.toml) | The name, tagline and contacts every repository shows. |
| [templates/](templates/) | The two files a repository copies: `showcase.toml` and `showcase.yml`. |
| [assets/](assets/) | The WarlockCode face and the Poppins subsets embedded in every image. |

## Use it in a repository

```yaml
# .github/workflows/showcase.yml
jobs:
  showcase:
    runs-on: ubuntu-latest
    permissions:
      contents: write
    steps:
      - uses: jmmana/.github/showcase@v1
```

```toml
# .github/showcase.toml
languages = ["en", "es"]

[packages]
pypi = ["sqlguardllm"]
npm = ["sqlguardllm"]
nuget = ["SqlGuardLlm"]
```

The first run creates a `badges` branch with the images and a `snippet.md` holding the README
blocks to paste. [STANDARD.md](STANDARD.md#6-adopting-the-standard) has the full checklist.

## Credits

Brand marks come from [Simple Icons](https://simpleicons.org) (CC0). The type is
[Poppins](https://github.com/itfoundry/Poppins) (SIL OFL 1.1, [license](assets/fonts/OFL.txt)).
