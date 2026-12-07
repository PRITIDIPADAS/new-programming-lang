# PASO: Programming Assembly Stack-Oriented

## General info

**Project name:** PASO: Programming Assembly Stack-Oriented

**Elevator pitch (168/200 characters):**

> PASO makes language internals visible: write English-like programs, then inspect their tokens, AST, bytecode, and stack execution in an interpreter and virtual machine.

## Project overview

PASO is an educational programming language designed to make the steps between writing source code and running a program visible. Its syntax uses readable, instruction-like statements such as `save 10 to score`, `show score`, `when score above 5 then`, and `repeat 3`. The goal is not to replace a production language. PASO is small enough to explore from end to end, while still supporting the central parts of a real language implementation.

A PASO program passes through a lexer, a recursive-descent parser, and an abstract syntax tree (AST). From that shared AST, it can follow either of two execution paths: a tree-walking interpreter evaluates it directly, or a compiler translates it into readable stack-based bytecode for PASO's virtual machine. This makes it possible to compare two execution strategies for the same source program and inspect the intermediate stages.

### What the language supports

- Dynamically typed variables and integer, float, string, and Boolean values.
- Arithmetic, comparison, and logical expressions with documented precedence.
- String concatenation, unary negation, and short-circuit `and` / `or` operations.
- Assignment, console output, and line-based input.
- `when` / `else` conditionals, `repeat` loops, and `while` loops.
- User-defined functions, parameters, return values, recursion, and local function scopes.
- Built-in `abs`, `len`, `max`, and `min` functions.
- Source-position-aware lexical and parser diagnostics, plus runtime errors.

### How it is built

The implementation uses Python's standard library and has no third-party runtime dependencies.

1. **Lexer:** converts source characters into tokens, including identifiers, keywords, literals, operators, comments, and source positions.
2. **Parser:** uses recursive descent and operator-precedence rules to build the AST and report syntax errors.
3. **AST:** represents statements and expressions as explicit nodes.
4. **Interpreter:** walks the AST directly, managing variables, function calls, local scopes, recursion, and I/O.
5. **Compiler:** translates AST nodes into stack-oriented bytecode and resolves symbolic jump labels.
6. **Virtual machine:** executes bytecode with an operand stack, instruction pointer, global storage, local frames, and a call stack.

### Exploring and testing PASO

The command-line tool can run a program with the interpreter, compile it for the VM, run both paths, display tokens or the AST, check syntax without executing, and trace VM instructions.

```bash
python paso.py examples/hello.paso
python paso.py examples/factorial.paso --compile
python paso.py examples/loops.paso --both
python paso.py examples/arithmetic.paso --tokens
python paso.py examples/arithmetic.paso --ast
python paso.py examples/arithmetic.paso --check
python paso.py examples/factorial.paso --compile --verbose
```

The repository includes demonstration programs for arithmetic, built-ins, conditionals, factorial, Fibonacci, FizzBuzz, functions and scope, GCD, hello world, input, logic, loops, and strings. The demo runner supports interpreter mode, VM mode, and an output-comparison mode.

Run the tests with:

```bash
python -m unittest discover -s tests -v
python demos.py compare
python -m compileall -q .
```

The automated tests cover the language front end, runtime behaviour, the supplied examples, and output parity between the interpreter and VM. They also include regression coverage for nested loops, unary negation, multiple and forward function calls, recursion, input, built-ins, local/global scope behaviour, and short-circuit logic.

### Documentation included

The project includes a language reference and EBNF grammar, architecture guide, bytecode reference, learning guide, roadmap, design notes, completion summary, project checklist, contributor guide, changelog, and a concise language description. The examples are executable `.paso` source files.

### Current scope and future work

PASO's implemented scope is intentionally defined and documented. The current language does **not** implement arrays, maps, user-defined types, classes, modules or imports, exceptions, `break` / `continue`, file or network APIs, a package manager, a JIT compiler, or native machine-code generation. These remain possible future extensions. They are not presented as completed features.

The next steps are to expand the language in small, specified increments. Each future feature should be supported consistently by both execution engines and accompanied by tests and documentation before it is described as implemented.

## Repository

[GitHub: PRITIDIPADAS/new-programming-lang](https://github.com/PRITIDIPADAS/new-programming-lang)
