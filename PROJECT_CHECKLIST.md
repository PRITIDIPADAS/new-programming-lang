# PASO Project Checklist

## Stage 0 — Define the language
- [x] Name, philosophy, design principles, syntax, and boundaries.
- [x] Lexical rules and literal types.
- [x] Statement and expression grammar.
- [x] Precedence, associativity, truthiness, and coercion semantics.
- [x] Function, scope, input, and error semantics.

## Stage 1 — Front end
- [x] Token enum and lexer.
- [x] Line/column diagnostics.
- [x] Comments and escaped strings.
- [x] AST model.
- [x] Recursive-descent parser.
- [x] Structural validation and EBNF reference.

## Stage 2 — Direct execution
- [x] Variable environment and nested function scopes.
- [x] Arithmetic, comparison, and Boolean expressions.
- [x] Conditions and both loop types.
- [x] Function calls, recursion, and return handling.
- [x] Built-ins and interactive input/output.

## Stage 3 — Compilation
- [x] Custom instruction representation.
- [x] AST-to-bytecode compiler.
- [x] Conditional and loop jump generation.
- [x] Symbolic label resolution.
- [x] Multiple functions and forward references.
- [x] Bytecode disassembler.

## Stage 4 — Virtual machine
- [x] Operand stack and instruction pointer.
- [x] Global variables and function-local frames.
- [x] Function call and return stack.
- [x] Arithmetic, comparison, logic, control-flow, and I/O instructions.
- [x] Built-in function calls and runtime error checks.
- [x] Verbose execution trace.

## Stage 5 — Demonstration and validation
- [x] Ten runnable demonstration programs.
- [x] Example files for every supported core construct.
- [x] Automated unit and behavioural tests.
- [x] Deterministic testing of interactive input.
- [x] Output parity checks for interpreter and VM.
- [x] Regression coverage for discovered compiler and VM defects.

## Stage 6 — Project completion
- [x] README and getting-started guide.
- [x] Language reference and architecture notes.
- [x] Bytecode specification and learning guide.
- [x] Contribution guide, changelog, and full checklist.
- [x] Python package metadata and CLI entry point.
- [x] GitHub Actions workflow.
- [x] Remove unrelated archive content and generated artifacts.
