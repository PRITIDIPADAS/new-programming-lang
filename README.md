# PASO

**PASO** (Programming Assembly Stack-Oriented) is an educational programming language with an English-like syntax, a tree-walking interpreter, a compiler that emits custom bytecode, and a stack-based virtual machine.

It is deliberately small enough to understand from end to end. You can inspect every stage between a source file and its execution: tokens, an abstract syntax tree (AST), bytecode instructions, function call frames, and the VM operand stack.


## Devpost project overview

**Elevator pitch:** PASO makes language internals visible: write English-like programs, then inspect their tokens, AST, bytecode, and stack execution in an interpreter and virtual machine.

The copy-ready project name, full overview, feature list, architecture, quick-start commands, documentation index, and implementation boundaries are collected in [DEVPOST_PROJECT_OVERVIEW.md](DEVPOST_PROJECT_OVERVIEW.md).

## At a glance

```paso
// A recursive function
func factorial(n)
  when n below 2 then
    return 1
  done
  return n times factorial(n minus 1)
end

save 6 to value
show "6! = " plus factorial(value)
```

PASO includes:

- Numeric, string, and Boolean literals, plus dynamically typed variables.
- Arithmetic, comparison, and logical expressions with documented precedence.
- Assignment, output, input, conditionals, fixed-count loops, and while loops.
- Functions, parameters, return values, recursion, and local function scopes.
- A direct AST interpreter and an independent compiler/VM execution path.
- A readable bytecode format, disassembler, and optional instruction trace.
- Built-ins: `abs`, `len`, `max`, and `min`.
- Examples and automated tests that compare the output of both execution engines.

PASO is a learning language, not a replacement for a production language. Its deliberate limits are listed in the [language reference](docs/LANGUAGE_REFERENCE.md).

## Requirements

- Python 3.9 or newer.
- No third-party runtime dependencies.

## Get started

Clone the repository, then run a sample program:

```bash
git clone https://github.com/PRITIDIPADAS/new-programming-lang.git
cd new-programming-lang
python paso.py examples/hello.paso
```

Run with the bytecode compiler and virtual machine:

```bash
python paso.py examples/factorial.paso --compile
```

Run the same source through both engines:

```bash
python paso.py examples/loops.paso --both
```

Run the ten built-in demonstration programs:

```bash
python demos.py             # interpreter
python demos.py vm          # compiler + VM
python demos.py compare     # compare every demo's output
```

Inspect the front end:

```bash
python paso.py examples/arithmetic.paso --tokens
python paso.py examples/arithmetic.paso --ast
python paso.py examples/arithmetic.paso --check
```

Trace every VM instruction:

```bash
python paso.py examples/factorial.paso --compile --verbose
```

See all commands with `python paso.py --help`.

### Optional editable installation

```bash
python -m pip install -e .
paso examples/hello.paso
```

## A small language tour

### Variables and expressions

```paso
save 10 to width
save 5 to height
save width times height to area
show area
show 10 plus 5 times 2
show (10 plus 5) times 2
```

The words `plus`, `minus`, `times`, and `over` are the canonical arithmetic operators. Their symbols `+`, `-`, `*`, and `/` are also accepted. `div` is integer floor division.

### Decisions

```paso
when area above 40 then
  show "large"
else
  show "small or equal"
done
```

An `else` branch may contain another `when` statement for an else-if chain.

### Loops

```paso
save 0 to i
while i below 3 do
  show i
  save i plus 1 to i
done

repeat 3
  show "This runs three times"
again
```

### Functions

```paso
func add(left, right)
  return left plus right
end

show add(20, 22)
```

Functions can call themselves or other functions, including functions defined later in the source file. Read access to global variables is allowed; assignments made inside a function belong to that function's local scope.

### Input and output

```paso
ask "What is your name? " to name
show "Hello, " plus name
```

Input is converted to an integer or float when possible. Otherwise, it remains a string.

## How PASO works

```text
                  ┌──────────────┐
                  │ PASO source  │
                  └──────┬───────┘
                         ▼
                  ┌──────────────┐
                  │    Lexer     │  characters → tokens
                  └──────┬───────┘
                         ▼
                  ┌──────────────┐
                  │    Parser    │  tokens → AST
                  └──────┬───────┘
                         ▼
                  ┌──────────────┐
                  │     AST      │
                  └───┬──────┬───┘
                      │      │
            interpret │      │ compile
                      ▼      ▼
                ┌────────┐ ┌──────────┐
                │   AST  │ │ Bytecode │
                │ visitor│ └────┬─────┘
                └───┬────┘      ▼
                    │      ┌──────────┐
                    │      │    VM    │
                    │      └────┬─────┘
                    ▼           ▼
                  Program output / runtime errors
```

| Component | Responsibility |
|---|---|
| `lexer.py` | Tokenizes source, tracks line/column positions, handles comments and strings. |
| `parser.py` | Recursive-descent parser; applies precedence rules and builds the AST. |
| `ast_nodes.py` | Dataclasses representing expressions and statements. |
| `interpreter.py` | Evaluates the AST directly, including function scopes and recursion. |
| `compiler.py` | Translates the AST into labelled stack bytecode and resolves jump addresses. |
| `vm.py` | Executes bytecode using an operand stack, global storage, local frames, and a call stack. |
| `paso.py` | Command-line interface for running and inspecting programs. |

More detail is available in [Architecture](docs/ARCHITECTURE.md), [Language Reference](docs/LANGUAGE_REFERENCE.md), [Bytecode Reference](docs/BYTECODE_REFERENCE.md), and the [Learning Guide](docs/LEARNING_GUIDE.md). The [Roadmap](docs/ROADMAP.md) separates the implemented core from optional future expansions.

## Project layout

```text
.
├── paso.py
├── demos.py
├── lexer.py
├── parser.py
├── ast_nodes.py
├── interpreter.py
├── compiler.py
├── vm.py
├── tests/
│   └── test_language.py
├── examples/
│   ├── hello.paso
│   ├── arithmetic.paso
│   ├── conditionals.paso
│   ├── builtins.paso
│   ├── logic.paso
│   ├── strings.paso
│   ├── functions_and_scope.paso
│   ├── loops.paso
│   ├── factorial.paso
│   ├── fibonacci.paso
│   ├── fizzbuzz.paso
│   ├── gcd.paso
│   ├── input.paso
│   ├── logic.paso
│   └── strings.paso
├── docs/
│   ├── LANGUAGE_REFERENCE.md
│   ├── ARCHITECTURE.md
│   ├── BYTECODE_REFERENCE.md
│   └── LEARNING_GUIDE.md
├── paso_language.md
├── DESIGN_NOTES.md
├── CONTRIBUTING.md
├── CHANGELOG.md
├── COMPLETION_SUMMARY.md
├── PROJECT_CHECKLIST.md
├── todo.md
├── test_all.py
├── .github/workflows/tests.yml
└── pyproject.toml
```

## Tests

Run the complete test suite:

```bash
python -m unittest discover -s tests -v
```

Or use the compatibility test runner:

```bash
python test_all.py
```

The suite checks the lexer and parser, exercises all example programs (including deterministic input), and asserts interpreter/VM output parity. It also includes regression tests for nested loops, unary negation, multiple functions, recursion, built-ins, and short-circuit logic.

## Design goals and non-goals

PASO makes the mechanics of a language visible rather than hiding them behind a large runtime. It uses explicit block terminators (`done`, `again`, `end`), dynamic values, recursive-descent parsing, and a portable stack VM. It does not currently include arrays, classes, modules, exceptions, a package ecosystem, file/network APIs, a JIT compiler, or native machine-code generation. These are possible future projects, not implemented features.

## Development

Read [CONTRIBUTING.md](CONTRIBUTING.md) before changing the language implementation. The project uses the Python standard library only; CI runs the tests and checks Python syntax.

---

PASO is intended to make programming-language construction approachable: small components, explicit rules, and two execution paths whose results can be compared.
