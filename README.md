# wrapdoc-cli

`wrapdoc` rewraps prose to a fixed column width and copies fenced or
indented code through untouched. It is aimed at notes files that mix long
hand-written paragraphs with shell snippets.

## Quick start

```sh
python cli.py notes.md --width 88
```

Rewrite the file in place:

```sh
python cli.py --in-place notes.md
```

Check a document without touching it:

```sh
python cli.py --check notes.md
```

## Options

| Flag | Default | Meaning |
| --- | --- | --- |
| `PATH...` | required | One or more files, or `-` to read stdin. |
| `-w`, `--width` | `88` | Target column for wrapped prose. |
| `-i`, `--in-place` | off | Rewrite each file instead of printing to stdout. |
| `-c`, `--check` | off | Print nothing; exit 1 when a file would change. |
| `--report-long` | off | Print a count of overlong lines to stderr. |

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | Nothing to do, or the rewrite succeeded. |
| `1` | `--check` found a file that would change. |
| `2` | Bad width, unreadable file, or `--in-place` with stdin. |

## Example

Input `notes.md`:

```
Release notes for the wrapper.

The wrapper keeps fenced blocks alone and only reflows the prose
around them.
```

`python cli.py notes.md --width 40` prints:

```
Release notes for the wrapper.

The wrapper keeps fenced blocks alone and
only reflows the prose around them.
```

## What is preserved

- Fenced blocks opened with three backticks or three tildes stay as written.
- Lines indented by four spaces or a tab are copied verbatim.
- Headings and list markers keep their hanging indents.

## Tests

```sh
python -m unittest discover -s tests
```
