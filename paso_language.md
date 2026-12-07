# PASO Language Specification

The maintained, complete language reference is in [`docs/LANGUAGE_REFERENCE.md`](docs/LANGUAGE_REFERENCE.md). It defines lexical rules, values, statements, expressions, operator precedence, functions, built-ins, scope, errors, grammar, and current limitations.

The implementation pipeline is documented in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md), and every virtual-machine instruction is listed in [`docs/BYTECODE_REFERENCE.md`](docs/BYTECODE_REFERENCE.md).

PASO is an educational language with two execution engines. The interpreter executes the parsed AST directly; the compiler converts that AST into custom stack bytecode for the PASO virtual machine. Both engines are tested for output parity.
