# Spurkauz

**[Check and edit an SRT file in your browser](https://davidpersonaldeveloperspace.github.io/spurkauz-plugins/srt/)**. Choose a UTF-8 subtitle file or paste the text. Review individual findings, preview a suggested change and save a separate copy. Your file stays on your device. Enter the video length in milliseconds to check the final timestamp. Choose **Beispiel prüfen** to try the two timing fixes on our sample.

**[Check subtitles locally or on pull requests](integrations/srt/README.md)**. The standalone Python checker catches overlapping cues and missing text. Try the passing and failing examples side by side. No Codex installation, API key or video required.

Spurkauz includes three independently installable Codex plugins. The interfaces and examples are in German. For offline use, extract [the current source archive](https://github.com/DavidPersonalDeveloperSpace/spurkauz-plugins/archive/refs/heads/main.zip) and open [docs/index.html](docs/index.html).

| Plugin | What it does |
|---|---|
| [Fallprobe](plugins/fallprobe/README.md) | Validates deduction grids, timelines and digit puzzles, checks that every clue is needed, and exports a self-contained game. |
| [Schnittkontrolle](plugins/schnittkontrolle/README.md) | Scans export folders for MP4/SRT issues, duplicates and readability. Measures loudness on request and exports an HTML report. |
| [Prüfgespräch](plugins/pruefgespraech/README.md) | Guides an oral mock exam using supplied material. Changes a single fact and schedules follow-up practice. |

Install the subtitle checker directly from GitHub with a compatible Codex CLI.

```sh
codex plugin marketplace add DavidPersonalDeveloperSpace/spurkauz-plugins
codex plugin add schnittkontrolle@spurkauz
```

Alternatively, register the catalogue from the extracted root folder. For example, to install Fallprobe, run

```sh
codex plugin marketplace add .
codex plugin add fallprobe@spurkauz
```

For the others, replace `fallprobe` with `schnittkontrolle` or `pruefgespraech`. Single-plugin archives have separate catalogue names and include their own commands. The Python utilities require Python 3.9+. Video checks use FFprobe. The optional loudness check uses FFmpeg. Local scripts and offline pages do not upload files. AI chat processing depends on your provider.

[MIT](LICENSE) covers the code, the skill instructions and technical documentation. See [additional terms](HINWEISE.md) for the three stories, artwork and branding.

## Maintenance and feedback

[@davidamon09-ui](https://github.com/davidamon09-ui) is the primary maintainer and handles bug reports, testing and releases. [Report a bug](https://github.com/DavidPersonalDeveloperSpace/spurkauz-plugins/issues/new?template=fehler.md) or [suggest an improvement after using a tool](https://github.com/DavidPersonalDeveloperSpace/spurkauz-plugins/issues/new?template=rueckmeldung.md). English and German are welcome. Issues are public, so please use fictional examples and keep original files private.

## Try the German examples

Open [the catalogue](docs/index.html) locally. The three game modes are [deduction](docs/elf-sekunden.html), [timeline](docs/faehre.html) and [code](docs/schliessfach.html). Compare the [caption report](docs/bericht.html) before and after the correction. The [study room](docs/lernraum.html) supports voluntary local storage and JSON exchange. Exports include study sources and self-assessments. Treat them as private files.
