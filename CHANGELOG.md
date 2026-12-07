# Changelog

## 1.0.0

- Established the PASO language reference and source-to-execution architecture.
- Implemented tokenization, recursive-descent parsing, AST nodes, an interpreter, a bytecode compiler, and a stack VM.
- Added variables, numeric/string/Boolean expressions, conditionals, repeat and while loops, functions, recursion, input/output, and built-ins.
- Added command-line inspection modes for tokens, AST, syntax checking, bytecode, and VM tracing.
- Corrected nested repeat loops, multiple function addresses, unary negation, local/global variable frame handling, and argument-count validation.
- Replaced the original smoke-test script with behavioural tests that compare interpreter and VM output.
