# PASO Implementation Checklist

This checklist records the complete core scope defined by the supplied PASO language specification. All items below are implemented and included in the repository.

## Part 1: Language definition

- [x] Define the language name, purpose, design principles, and syntax.
- [x] Specify literals, identifiers, keywords, comments, and strings.
- [x] Specify variables and dynamic values.
- [x] Specify arithmetic, comparison, logical, and unary operators.
- [x] Specify operator precedence and associativity.
- [x] Specify assignment, output, input, conditionals, and both loop forms.
- [x] Specify functions, parameters, returns, recursion, and scoping.
- [x] Specify built-in functions and runtime errors.
- [x] Document implemented limitations and intentionally excluded features.

## Part 2: Core implementation

- [x] Lexer with token types, comments, strings, escapes, and source positions.
- [x] AST node definitions for all supported statements and expressions.
- [x] Recursive-descent parser with precedence and structural validation.
- [x] Direct AST interpreter.
- [x] Bytecode compiler with symbolic labels and address resolution.
- [x] Stack-based virtual machine and function call frames.
- [x] Interpreter/VM parity for scoping, recursion, built-ins, I/O, and control flow.

## Part 3: Demonstration programs

- [x] Hello world and output.
- [x] Arithmetic and operator precedence.
- [x] Nested conditionals and Boolean logic.
- [x] Repeat, while, and nested loops.
- [x] Factorial and recursive functions.
- [x] Fibonacci sequence.
- [x] FizzBuzz and integer division.
- [x] Greatest common divisor.
- [x] Function arguments and global/local scope.
- [x] Built-in functions, strings, and input.

## Part 4: Developer and user documentation

- [x] README and quick-start instructions.
- [x] Full language reference and EBNF grammar.
- [x] Architecture and implementation guide.
- [x] Bytecode instruction reference.
- [x] Learning guide from source code to VM execution.
- [x] Design notes, changelog, contribution instructions, and project layout.

## Part 5: Validation and delivery

- [x] Test lexical and syntax errors.
- [x] Test operator precedence, aliases, strings, and comments.
- [x] Test all example programs in both execution modes.
- [x] Assert exact interpreter/VM output parity.
- [x] Add regression tests for nested loops, multiple function addresses, recursion, unary negation, scope, short-circuit logic, built-ins, input, and function arity.
- [x] Provide CLI modes for execution, compilation, tokens, AST, syntax checking, and VM tracing.
- [x] Add Python packaging metadata and a console entry point.
- [x] Add continuous integration for the test suite and Python compilation.
- [x] Verify that the repository contains only relevant PASO project files.

## Scope note

The separate narrative `building_paso_complete.md` discusses possible later-stage features such as arrays, garbage collection, pattern matching, algebraic data types, modules, and JIT compilation. Those features are not part of the implemented core specification and are not claimed as complete in this repository. They remain potential future versions rather than hidden or untested functionality.
