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

---

# About the project: Devpost story

## Inspiration

I built PASO around a question that often gets hidden when we learn to program: what actually happens between writing a line of code and seeing its result?

A program is not executed directly from the words on the screen. Its source has to be tokenized, parsed, represented as a structure, and then executed by some runtime. I wanted to make those stages visible in one small project instead of treating them as a black box. I also wanted the language itself to be readable enough that someone learning programming-language design could focus on the mechanics rather than spend most of their time decoding complicated syntax.

That led to PASO, or Programming Assembly Stack-Oriented. Its English-like instructions are deliberately explicit: `save 10 to score`, `show score`, `when score above 5 then`, and `repeat 3`. The deeper idea is that the same PASO program can be run in two different ways, so the results and implementation strategies can be compared.

## What it does

PASO is a small educational programming language with a complete source-to-execution pipeline. A PASO source file first passes through a lexer, which turns characters into tokens. A recursive-descent parser then turns those tokens into an abstract syntax tree (AST).

From that shared AST, PASO offers two execution paths:

- **Interpreter:** walks the AST directly and evaluates the program.
- **Compiler and virtual machine:** translates the AST into readable stack-based bytecode, then executes that bytecode on PASO's own virtual machine.

The language supports dynamically typed variables and integer, floating-point, string, and Boolean values. It includes arithmetic, comparison, logical operations, unary negation, string concatenation, assignment, console output, and line-based input. Control flow includes `when` / `else` conditionals, fixed-count `repeat` loops, and `while` loops. It also supports user-defined functions, parameters, return values, recursion, local function scopes, and global-variable reads from functions.

PASO includes the built-in functions `abs`, `len`, `max`, and `min`. Its command-line interface can run a source file, compile and run it on the VM, run it through both execution engines, display tokens, print the AST, check syntax without executing, and show a verbose VM instruction trace. A disassembler makes the generated bytecode readable.

The repository contains runnable examples for hello world, arithmetic, conditionals, loops, factorial, Fibonacci, FizzBuzz, GCD, built-ins, strings, function scope, and input. The demo runner can execute its ten demonstrations with the interpreter, the VM, or compare their output.

## How we built it

PASO is implemented in Python using the standard library. It requires Python 3.9 or newer and has no third-party runtime dependencies.

I divided the implementation into small parts so each stage has a clear responsibility:

1. **Lexical analysis — `lexer.py`:** scans source text and recognizes keywords, identifiers, numbers, strings, operators, punctuation, and comments. It tracks line and column positions so lexical and syntax errors can identify where a problem occurred. Strings support common escape sequences, and both single-line and block comments are supported.
2. **Parsing — `parser.py`:** uses recursive descent rather than an external parser generator. Separate parsing methods represent the expression-precedence levels, making the grammar easier to follow. It validates structural rules such as top-level function definitions, unique function names, valid return placement, and reserved names.
3. **Syntax representation — `ast_nodes.py`:** defines data classes for the expressions and statements that make up the language, including literals, variables, unary and binary operations, function calls, assignments, input/output, conditionals, loops, functions, and returns.
4. **Direct execution — `interpreter.py`:** visits the AST and evaluates each node. It maintains global variables, a stack of local function scopes, a function table, and input/output callbacks. This supports recursion, forward function calls, and predictable local assignment.
5. **Compilation — `compiler.py`:** visits the same AST but emits human-readable bytecode instructions. It uses symbolic labels for branches and loops, then resolves those labels into instruction addresses after code generation. Function bodies are appended with their starting addresses recorded for calls.
6. **Virtual machine — `vm.py`:** executes the bytecode with an instruction pointer and operand stack. It also maintains global storage, local function frames, and a call stack containing return addresses and saved frames.
7. **Command line and project tooling — `paso.py`, `demos.py`, and the tests:** provide execution and inspection modes, runnable demonstrations, regression tests, and checks that the interpreter and VM behave consistently.

The project also includes a language reference with an EBNF grammar, architecture documentation, a bytecode reference, a learning guide, design notes, a roadmap, contribution instructions, a changelog, a completion summary, a project checklist, packaging metadata, and a GitHub Actions workflow.

## Challenges we ran into

The biggest challenge was not getting one engine to run a sample program. It was making two separate execution engines agree on the meaning of the language, including nested control flow, function calls, variable scope, input, and edge cases.

Several bugs became visible only when the compiler and VM were tested with more complex programs:

- **Nested repeat loops:** loop counters and limits could interfere with each other when nested. The compiler now uses reserved temporary variable names for each loop instead of relying on a shared stack position.
- **Function addresses:** function entry points were not being registered independently, which could send calls to the wrong bytecode location. The compiler now records each function's actual start address after emitting its body.
- **Unary negation and operand order:** stack instructions consume operands in a defined order. The compiler and VM needed to agree on that order for negative expressions as well as ordinary binary operations.
- **Variable frames:** execution in the main program and inside a function must use the correct global or local storage. The interpreter and VM were corrected so that function-local assignments do not accidentally behave like main-program assignments.
- **Repeat counts and function calls:** a repeat count must be evaluated once before its loop begins, and calls must reject the wrong number of arguments. Both behaviours now have regression tests.
- **Interpreter/VM consistency:** short-circuit Boolean logic and built-in functions needed matching behaviour in both engines.

Testing was another important challenge. A smoke test that merely checks whether a program finishes is not enough to prove that an interpreter and a VM agree. I replaced that approach with behavioural tests that capture and compare actual program output. The suite checks normal cases, errors, recursion, nested loops, scope, input, and the supplied examples.

## Accomplishments that we're proud of

The main accomplishment is that PASO is not just a syntax demonstration or a collection of language notes. It has a connected implementation from source text to execution, with two working routes from the same AST.

The finished core includes a lexer with source-position diagnostics, a recursive-descent parser, AST data classes, a tree-walking interpreter, a bytecode compiler, a stack-based virtual machine, a disassembler, and a command-line interface for inspecting the stages. It also has a documented grammar, a learning guide, a bytecode reference, runnable examples, project packaging, and automated CI.

The verification results are concrete:

- **21 automated tests pass** in the test suite.
- **All 10 built-in demonstrations match** when run through the interpreter and the compiler/VM path.
- Python's `compileall` check completes successfully.
- The GitHub Actions workflow runs the tests and Python compilation checks for Python 3.9, 3.11, and 3.12.

I am especially proud that the project can show both the high-level structure of a program and the lower-level mechanics that execute it. A learner can inspect tokens, see the AST, read the bytecode, and trace how the VM's instruction pointer and operand stack change.

## What we learned

Building PASO made the separation between language syntax and language execution much clearer. The lexer should decide where tokens begin and end; the parser should decide how those tokens form valid expressions and statements; the AST should preserve program structure; and the interpreter or compiler should define what that structure means at runtime.

We also learned why operator precedence, evaluation order, function frames, return addresses, jump targets, and stack effects need explicit rules. A small language still needs careful design. For example, a loop that works by itself may fail when nested, and a recursive function can expose errors in call-frame handling that a simple one-call example will never reveal.

Having an interpreter and a VM turned that lesson into something testable. Instead of assuming that two implementations are equivalent, PASO can run the same source through both and compare their output. That approach changed how we think about correctness: examples are useful for demonstration, but regression tests and edge cases are what help keep language behaviour consistent as the project grows.

## What's next for PASO: Programming Assembly Stack-Oriented

The current release focuses on the documented core language. The next stage is to extend it carefully without losing the readability and inspectability that motivated the project.

The roadmap includes:

- A richer data and memory model, including heap-managed compound values, arrays, indexing, nested arrays, iteration, and eventually mark-and-sweep garbage collection.
- More expressive language features such as pattern matching, algebraic data types, explicit mutable and immutable declarations, and exception handling.
- Better support for larger programs through modules, namespaces, imports, and a more complete standard library for mathematics, strings, and collections.
- Developer tools such as an interactive REPL, source formatter, and linter.
- Runtime and compiler improvements such as bytecode optimization, a serialized bytecode format, and eventually a JIT or native-code backend.

These items are future work, not features already implemented. Each one will need a written language design, matching behaviour in the interpreter and VM, regression tests, and updated documentation before it becomes part of the supported language.

The direction for PASO is to grow from a compact learning language into a more capable experimental language while keeping its internal stages understandable. The goal is still the same: make it possible to see not only what a program does, but how a programming language turns source code into execution.
