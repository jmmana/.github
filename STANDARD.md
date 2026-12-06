# Repository standard

Every public repository by [jmmana](https://github.com/jmmana) follows this page. Read it before
you create a repository or touch a README.

Each repository shows **its own** live numbers: its own config, its own hourly workflow and its
own images branch. This repository holds only the rules, the drawing code and the shared assets.

![What a README looks like with the standard](docs/preview-dark.png)

## 1. What a repository needs

| File | When | What it is |
|---|---|---|
| `.github/showcase.toml` | always | The packages per registry, the languages and an optional analytics link. Copy [templates/showcase.toml](templates/showcase.toml). |
| `.github/workflows/showcase.yml` | always | Calls the [showcase action](showcase/action.yml) every hour. Copy [templates/showcase.yml](templates/showcase.yml). |
| `README.md` | always | Header and footer in the order below. |
| `README.es.md` | Spanish readers | The same README in Spanish, with `languages = ["en", "es"]`. |
| A line in `AGENTS.md` or `CLAUDE.md` | always | `README and analytics follow https://github.com/jmmana/.github/blob/main/STANDARD.md`. |

A repository that does not ship packages keeps the config with an empty `[packages]` table. It
then gets only the author section.

## 2. README header, top to bottom

Every header has the same shape. sqlguardllm is the reference:

```markdown
<div align="center">

<picture>…project logo, light and dark, width="380"…</picture>

### One sentence that says what the project is.

One plain paragraph: what it does and for whom.

<!-- from snippet.md: header -->
…ecosystem buttons…

…total downloads pill…

…one card per registry…

[![CI](…)](…) [![License](…)](…) [![Python](…)](…)   <!-- one row, flat style -->

**English** · [Español](README.es.md)

**[Docs](…)** · **[Demo](…)** · …

</div>
```

1. **Project logo**: a `<picture>` with a light and a dark SVG. A full-width banner may replace it.
2. **The promise**: `### One sentence`, then one paragraph. Nothing else goes above the
   buttons: no badges and no language links.
3. **Ecosystem buttons**: where the project is listed, integrated or demonstrated, such as the MCP
   Registry, LangChain, a container image, live examples or the docs. Declare them under
   `[[buttons]]` in `showcase.toml`. The action draws them in the same shape as the contact
   buttons. Do not use `for-the-badge` shields here.
4. **Total downloads**: the exact sum, in a blue pill.
5. **One card per registry**, in the order PyPI, npm, NuGet. Show only the registries the
   project ships to.
6. **Small badges**: one row in shields.io's default flat style, such as CI, license, language,
   version and one notable dependency.
7. **Language switch**: the current language in bold and the others as links. Then the most
   useful links.

Items 3 to 5 come from the images branch: paste them from `snippet.md` there. Do not use
shields.io for download counts. Its NuGet badge reads a search replica that can lag for days,
and its npm badge is an 18-month total while npmjs.com shows a weekly one.

### Buttons

```toml
[[buttons]]
label = "MCP Registry"
icon = "mcp"            # mcp, langchain, docker, github, npm, nuget, pypi, globe, book, play
url = "https://registry.modelcontextprotocol.io/…"
# label_es = "…"        # optional label per language
# url_es = "…"          # optional link per language
# color = "#0f766e"     # optional; each icon has a default
```

## 3. README footer

The README ends with two sections, also pasted from `snippet.md`:

- `## Downloads` (`## Descargas`): the chart of downloads per day for the last 30 days, stacked by
  registry. A project younger than that starts at its first download.
- `## Built by` (`## Autor`): the author card, then the contact buttons.

## 4. How the numbers stay live

The workflow runs every hour, and GitHub serves the images with a 5-minute cache. A number on a
card is never older than the registry's own page by more than about an hour.

| Registry | Lifetime total | Per day | The card links to |
|---|---|---|---|
| PyPI | pepy.tech (mirrors and CI included) | pepy.tech, or pypistats.org if pepy is down | pepy.tech, which shows the same number |
| npm | npm downloads API, summed one year at a time (it refuses ranges over 18 months) | npm downloads API | npm-stat.com, which shows a total (npmjs.com only shows the last week) |
| NuGet | NuGet Search, the larger of its two regional replicas | the difference between our end-of-day totals | nuget.org |

- **Totals never go backwards.** Each package keeps the larger of the fresh count and the last
  known one, so a registry that is down changes nothing.
- **No registry is real time.** PyPI and npm publish once a day, and NuGet every few hours.
- **NuGet has no daily history API.** Its bars start the day after a repository adopts the
  standard, and the chart says so until they fill in.

## 5. Visual rules

| Element | Size | Colors |
|---|---|---|
| Registry card | 264 x 84 | Teal frame `#14b8a6`. Number gradients: PyPI teal/green, npm coral, NuGet sky blue. |
| Total pill | 44 tall, width fits the text | Blue `#2563eb` to `#3b82f6`. |
| Chart | 800 x 268 | Same frame and registry colors as the cards. |
| Author card | 84 tall | WarlockCode orange `#fdac36` frame and slate `#363e48`, with the face logo on a white tile. |
| Contact button | 36 tall | Each brand's color, with white text at 4.5:1 or more. |

- **Type.** All type is Poppins (SIL OFL), embedded in every SVG. GitHub's image proxy cannot
  load outside fonts, so this keeps the images identical on every system.
- **Numbers.** Card numbers are compact and rounded down (7.9K, 2.1K, 730). The total and the
  chart are exact.
- **Themes.** Every themed image has a light and a dark file, which the README picks with
  `<picture>`. Contact buttons look the same in both themes.
- **Motion.** Only the chart moves: a sheen sweeps once across bars that are always drawn at
  full height, so a frozen first frame still shows the data. It never plays under
  `prefers-reduced-motion`.

## 6. Adopting the standard

1. Copy `templates/showcase.toml` to `.github/showcase.toml` and list the packages.
2. Copy `templates/showcase.yml` to `.github/workflows/showcase.yml`. Repositories scored by
   OpenSSF Scorecard pin the action by commit SHA with a `# v1` comment.
3. Run the workflow once: Actions → Showcase → Run workflow, or push the config to `main`.
4. On the `badges` branch, open `snippet.md` and paste its blocks where sections 2 and 3 say.
5. Check the README on GitHub in both light and dark mode.
6. Add the `AGENTS.md` or `CLAUDE.md` line from section 1.

## 7. Changing the standard

Change the code or the rules here, in a pull request with green tests.

- **Compatible changes** move the `v1` tag, and every repository picks them up on its next hourly
  run. Examples: a new color, a better source, a fix.
- **Breaking changes** get a `v2` tag, and repositories move when someone updates them. Examples:
  renamed files, new required inputs.

## 8. Author and contacts

[`showcase/author.toml`](showcase/author.toml) holds the name, the tagline and the contact links
for every repository. A repository can override any key under `[author]` in its own config.
An empty value hides that button.
