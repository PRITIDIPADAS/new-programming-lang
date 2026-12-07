# PASO Completion Summary

## Project

PASO (Programming Assembly Stack-Oriented) is an educational language with an English-like syntax, an AST interpreter, a bytecode compiler, and a stack-based virtual machine.

## Delivered components

### Language front end

- `lexer.py`: tokenization, keywords, identifiers, numeric and string literals, escapes, comments, source positions, and lexical errors.
- `parser.py`: recursive-descent parser, precedence handling, function/return validation, and parse diagnostics.
- `ast_nodes.py`: data classes for values, expressions, calls, assignments, I/O, control flow, functions, returns, and expression statements.

### Execution engines

- `interpreter.py`: direct AST execution, dynamic values, local/global lookup, recursion, built-ins, I/O, and runtime diagnostics.
- `compiler.py`: AST-to-bytecode translation, labelled jump generation, function-address registration, and disassembly-friendly instructions.
- `vm.py`: operand stack, instruction pointer, local frames, call stack, input/output, arithmetic, control flow, built-ins, and bytecode execution.
- `paso.py`: CLI for normal interpretation, compiler/VM mode, both modes, tokens, AST, syntax checking, and verbose VM tracing.

### Demonstrations and documentation

- `examples/`: runnable programs for hello world, arithmetic, conditionals, loops, factorial, Fibonacci, FizzBuzz, GCD, built-ins, strings, function scope, and input.
- `demos.py`: ten self-contained demos that can run through the interpreter, VM, or a parity comparison.
- `docs/LANGUAGE_REFERENCE.md`: supported syntax, semantics, grammar, scope, built-ins, errors, and limitations.
- `docs/ARCHITECTURE.md`: front end, interpreter, compiler, VM, and extension workflow.
- `docs/BYTECODE_REFERENCE.md`: opcode set, stack effects, call convention, and control flow.
- `docs/LEARNING_GUIDE.md`: step-by-step path from source text to tokens, AST, bytecode, and execution.
- `README.md`, `DESIGN_NOTES.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `paso_language.md`, and `todo.md`.

### Quality and delivery

- `tests/test_language.py`: unit and behavioural tests, including exact execution parity across all examples.
- `.github/workflows/tests.yml`: automated tests and Python compilation checks on pushes and pull requests.
- `pyproject.toml`: dependency-free project metadata and `paso` command entry point.

## Correctness fixes made during completion

The supplied source was a useful starting implementation, but several tests were not validating what they claimed. The implementation now fixes nested repeat-loop state corruption, function addresses that were all registered at the same location, unary negation's operand order, main/function variable-frame handling, repeat-count evaluation and conversion, and function argument-count checks. The interpreter and VM now share short-circuit Boolean semantics and matching built-ins.

## Verification

Run:

```bash
python -m unittest discover -s tests -v
python demos.py compare
python -m compileall -q .
```

The automated suite compares actual output from both engines rather than only checking process completion. It covers the supplied demos, nested loops, recursion, multiple/forward function calls, global reads, local writes, input, built-ins, operator precedence, unary negation, short-circuit logic, lexical errors, and parser restrictions.

## Scope boundary

The completed project implements the core feature set in `docs/LANGUAGE_REFERENCE.md`. Arrays, a heap/garbage collector, pattern matching, algebraic data types, a module/package system, a JIT, native machine-code output, and a large standard library are not implemented. They are possible future extensions and are not represented as completed features.
