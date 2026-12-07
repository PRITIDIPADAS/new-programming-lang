# Contributing to PASO

Thank you for helping improve PASO. Keep changes small, documented, and consistent between the direct interpreter and compiler/VM.

## Development setup

PASO uses only the Python standard library.

```bash
git clone https://github.com/PRITIDIPADAS/new-programming-lang.git
cd new-programming-lang
python -m unittest discover -s tests -v
```

## Change checklist

When changing language behaviour:

1. Update `docs/LANGUAGE_REFERENCE.md` first so the intended semantics are clear.
2. Update lexer, parser, and AST definitions when syntax or structure changes.
3. Implement the behaviour in `interpreter.py`.
4. Implement equivalent bytecode and VM behaviour when the feature needs new instructions.
5. Add tests that assert exact results in both execution modes.
6. Add or update a `.paso` example.
7. Update the architecture or bytecode documentation when internal behaviour changes.

## Tests expected for a language feature

Cover ordinary inputs, boundary inputs, nested use, function calls/recursion where applicable, and error behaviour. The test suite should compare output from both engines rather than merely checking that each process exits.

Run:

```bash
python -m unittest discover -s tests -v
python -m compileall -q .
```

## Style

- Prefer the standard library and clear names.
- Keep parser errors specific and source-position aware.
- Avoid undocumented syntax aliases.
- Do not claim a feature is implemented until both engines and tests support it.
- Keep generated files, caches, and local environments out of commits.
