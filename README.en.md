# Spurkauz

Three independently installable Codex plugins. The learning prompts, game and interfaces are in German. Download and extract the complete project, then open [docs/index.html](docs/index.html) locally to try the browser demos.

| Plugin | What it does |
|---|---|
| [Fallprobe](plugins/fallprobe/README.md) | Validates deduction grids, timelines and digit puzzles, checks that every clue is needed, and exports a self-contained game. |
| [Schnittkontrolle](plugins/schnittkontrolle/README.md) | Scans export folders for MP4/SRT issues, duplicates and readability. Measures loudness on request and exports an HTML report. |
| [Prüfgespräch](plugins/pruefgespraech/README.md) | Guides an oral mock exam using supplied material. Changes a single fact and schedules follow-up practice. |

In the extracted root folder, register the local catalogue in a compatible Codex CLI, then select the plugin you want. For example, to install Fallprobe, run

```sh
codex plugin marketplace add .
codex plugin add fallprobe@spurkauz
```

For the others, replace `fallprobe` with `schnittkontrolle` or `pruefgespraech`. Single-plugin archives have separate catalogue names and include their own commands. The Python utilities require Python 3.9+. Video checks use FFprobe. The optional loudness check uses FFmpeg. Local scripts and offline pages do not upload files. AI chat processing depends on your provider.

[MIT](LICENSE) covers the code, the skill instructions and technical documentation. See [additional terms](HINWEISE.md) for the three stories, artwork and branding.

## Try the German examples

Open [the catalogue](docs/index.html) locally. The three game modes are [deduction](docs/elf-sekunden.html), [timeline](docs/faehre.html) and [code](docs/schliessfach.html). Compare the [caption report](docs/bericht.html) before and after the correction. The [study room](docs/lernraum.html) supports voluntary local storage and JSON exchange. Exports include study sources and self-assessments. Treat them as private files.
