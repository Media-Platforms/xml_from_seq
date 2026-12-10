# Agent guidance for xml_from_seq

Every tracked text file in the repo must end with exactly one linefeed (`LF`) newline character.

## Formatting

- Code lines are at most 100 characters, including in tests. Refactor any line that is longer.
- Don't hard-wrap prose in Markdown files. Write each paragraph or list item on one line.
- Every file ends with exactly one newline. No line has trailing whitespace, and blank lines contain no whitespace.
- Use single quotes for strings, unless the string contains a single quote.
- Don't put parentheses around a tuple that fits on one line: `parts = '<?xml', attributes(attrs), '?>\n'`, not a redundant wrapper tuple.

## Names

- Module-level constants are `ALL_CAPS` (for example `XML_10_INVALID`, `INLINE`, `CDATA`).
- Functions and other names are `snake_case`.
- Don't start function or variable names with `_` to mark them private. (Standard `if __name__ == '__main__'` is fine.)

## Order and imports

- Functions appear in top-down call order: a caller comes before the functions it calls, so the file reads from top to bottom. If `XML` uses `element_or_text`, `XML` is defined first.
- All imports go at the top of the file, in tests too. The only exception is an import that would otherwise be circular, with a comment starting `# Avoid circular import:`.

## Expressions and types

- Don't use a walrus (`:=`) in a condition when the variable is used after the condition. Assign on its own line, then test.
- Write `T | None`, not `Optional[T]`, and `T1 | T2`, not `Union[T1, T2]` (when type hints are used).
- Use the built-in `dict` and `list`, not `typing.Dict` or `typing.List`.

## Tests and docs

- Cover changed behavior with unit tests in `test.py`. CI runs `pip install .` and `python -m unittest test -v` on Python 3.10 through 3.15.
- Keep `README.md` accurate when behavior or packaging changes.
- Package metadata lives in `pyproject.toml` (version **0.3.4**). There is no `setup.py`.
