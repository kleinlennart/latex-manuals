# latex-manuals

An agent skill that looks up LaTeX package options in the manual of the exact version that compiles your paper, instead of guessing them from memory. It works with TeX Live and with TinyTeX, which comes without manuals.

```text
$ python3 manual.py siunitx tikz
siunitx 3.6.8, r81391, as installed
   4997 lines  ~/.cache/latex-manuals/siunitx-r81391/text/siunitx.txt
tikz (part of pgf) 3.1.12, r79866, as installed
  …
```

## Install

Run this in the repo of your paper:

```sh
npx skills add kleinlennart/latex-manuals
# or, with the GitHub CLI
gh skill install kleinlennart/latex-manuals latex-manuals --scope project
```

To install a fixed [release](https://github.com/kleinlennart/latex-manuals/releases):

```sh
npx skills add kleinlennart/latex-manuals#v1.0.0
gh skill install kleinlennart/latex-manuals latex-manuals@v1.0.0 --scope project
```

Commit the new files. The skill then belongs to the paper, and your coauthors have the same version. Your agent uses it when it writes LaTeX, or when you ask about a package.

It needs Python 3.9 or newer, `tlmgr` (part of TeX Live and TinyTeX, not of MiKTeX), and `pdftotext` for manuals that are only a PDF (`brew install poppler`, `apt install poppler-utils`, or `choco install poppler`).

## How it works

1. **Which version?** The one of the day in `.texlive-snapshot`, else the installed one.
2. **Where is the manual?** In your TeX installation, else in a cache for all projects. If it is in neither, `tlmgr` downloads it into the cache from CTAN or the [daily TeX Live archive](https://www.texlive.info/).
3. The agent searches the manual, tries the command in a small document, and then changes your paper.

Your installed packages stay as they are.

## Pin a paper to a day

TeX Live has an archive of every day, so one date in the paper's repo tells every coauthor which packages and manuals belong to it:

```sh
python3 manual.py --pin 2026-12-22    # writes .texlive-snapshot
python3 manual.py --check             # do the installed packages match?
```

The day has to be from the same TeX Live year as your installation.

## Development

| Path | What it is |
| --- | --- |
| `skills/latex-manuals/` | The skill. Only this folder gets installed. |
| `tests/test_manual.py` | Tests with a real TeX Live, on Linux, macOS, and Windows in CI. |
| `tests/tinytex-manuals.sh` | Shows what TinyTeX does with manuals, in two throwaway copies (macOS). |

```sh
uvx --with pytest-xdist pytest -n 4
```

## License

MIT
