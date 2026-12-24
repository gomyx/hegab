# hegab

hegab is a Python utility that inspects file paths for glob expand issues and returns a precise exit code.

hegab - glob expand for file paths, in Python

## More docs

- [Usage](./USAGE.md)
- [Design](./DESIGN.md)

## Running it

```sh
python -m hegab sample.path
```

From code:

```python
from main import run

code = run(["--fail-fast", "sample.path"])
raise SystemExit(code)
```

Exit codes: 0 clean, 1 findings, 2 unreadable input.

## Motivation

It is easy to assume this is solved. It is not: case-insensitive file systems make Readme.md and README.md collide, while symlinks can make two different paths point to one file.

## Getting it

```sh
pip install git+https://github.com/gomyx/hegab
```

Single file, standard library only. Works on Python 3.10 or newer.

## What it catches

- Unicode file names may be stored in NFC or NFD depending on the OS.
- Windows accepts both slashes but some APIs only one.
- Reserved names like CON and NUL cannot be files on Windows.

## Flags

| Option | Effect |
|---|---|
| `-` | read from stdin |
| `--silent` | suppress output; rely on the exit code |
| `--fail-fast` | stop at the first finding |
| `--write` | save a repaired copy as <input>.fixed |
| `--format ndjson` | one JSON object per finding |

## Known gaps

Only the common dialects are covered; exotic ones are reported as unknown.

## Questions

**Does it work in pipelines?**
That is the main use. Check the exit code, or parse the ndjson.

**Will it modify my file paths?**
No. `--write` creates a separate file and leaves the original alone.

**Is the ordering deterministic?**
Findings are ordered by position, then by rule name.


## Helping out

If it mis-reports something, attach the input; that is all I need.

## Notes on file paths

Case-insensitive file systems make Readme.md and README.md collide. Symlinks can make two different paths point to one file. Unicode file names may be stored in NFC or NFD depending on the OS. Windows accepts both slashes but some APIs only one. Reserved names like CON and NUL cannot be files on Windows. Path length limits differ between systems and APIs.

## Sample output

```
hegab [note] path #1: case-insensitive file systems make Readme.md and README.md c
hegab [note] path #2: symlinks can make two different paths point to one file
hegab [note] path #3: Unicode file names may be stored in NFC or NFD depending on 
hegab [repair] path #4: Windows accepts both slashes but some APIs only one
hegab [note] path #5: reserved names like CON and NUL cannot be files on Windows
hegab [repair] path #6: path length limits differ between systems and APIs
hegab [pass] path #7: case-insensitive file systems make Readme.md and README.md c
hegab [pass] path #8: symlinks can make two different paths point to one file
```

## Tests

Each rule has a fixture under tests/ and an expected report; the runner diffs them exactly. A fixed bug gets a new fixture.

## Choices made

Findings go to stdout, diagnostics to stderr. Strict by default, with flags to loosen. Ambiguity is reported, never guessed.

## History

- main: work in progress.
