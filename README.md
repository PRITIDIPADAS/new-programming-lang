# PASO

**PASO (Programming Assembly Stack-Oriented)** is a small educational programming language built to be understood end to end. It includes a lexer, recursive-descent parser, abstract syntax tree, tree-walking interpreter, bytecode compiler, and stack-based virtual machine.

> The full source tree, tests, examples, documentation, and project metadata are currently packaged in the downloadable archive: [PASO-source.tar.gz](./PASO-source.tar.gz).

## Features

- Numeric, string, and Boolean values with dynamically typed variables.
- Arithmetic, comparison, and logical expressions with documented precedence.
- Assignment, output, input, conditionals, fixed-count loops, and while loops.
- Functions, parameters, return values, recursion, and local function scopes.
- Two independent execution paths: direct AST interpretation and compiled bytecode on a VM.
- Built-in functions: `abs`, `len`, `max`, and `min`.
- Bytecode disassembly and optional VM instruction tracing.
- Ten runnable demonstration programs and automated parity tests.

## Quick start

Requirements: Python 3.9 or newer. There are no third-party runtime dependencies.

Download and extract the archive, then run:

```bash
python paso.py examples/hello.paso
python paso.py examples/factorial.paso --compile
python paso.py examples/loops.paso --both
```

Run the demonstrations and tests:

```bash
python demos.py compare
python -m unittest discover -s tests -v
```

Inspect tokens, the AST, or syntax without executing:

```bash
python paso.py examples/arithmetic.paso --tokens
python paso.py examples/arithmetic.paso --ast
python paso.py examples/arithmetic.paso --check
```

## Example

```paso
func factorial(n)
  when n below 2 then
    return 1
  done
  return n times factorial(n minus 1)
end

save 6 to value
show "6! = " plus factorial(value)
```

## Architecture

```text
PASO source
    |
   Lexer  -> tokens
    |
  Parser  -> AST
    |
    +----> Tree-walking interpreter ----> output
    |
    +----> Bytecode compiler -> Stack VM -> output
```

Core modules in the archive:

| File | Purpose |
|---|---|
| `lexer.py` | Tokenization and source-position-aware errors |
| `parser.py` | Recursive-descent parser and operator precedence |
| `ast_nodes.py` | AST node definitions |
| `interpreter.py` | Direct AST execution and function scopes |
| `compiler.py` | Bytecode generation and jump-label resolution |
| `vm.py` | Stack machine, call frames, and runtime |
| `paso.py` | Command-line interface |
| `demos.py` | Ten demonstration programs |
| `tests/test_language.py` | Automated tests and interpreter/VM comparisons |

## Documentation

The archive contains the language reference, grammar, architecture guide, bytecode reference, learning guide, design notes, completion checklist, contribution guide, changelog, and roadmap.

PASO is an educational language and currently focuses on its documented core. Larger production-language features such as modules, user-defined data types, a garbage-collected heap, JIT compilation, and a broad standard library are future directions, not claimed as implemented.

## Project status

- 21 automated tests pass.
- All 10 built-in demos produce matching output in the interpreter and VM.
- Python bytecode compilation checks pass.
- A GitHub Actions workflow is included in the source archive.

See [the complete source archive](./PASO-source.tar.gz) for the full project.


The complete implementation and documentation are included in the published PASO source archive.
