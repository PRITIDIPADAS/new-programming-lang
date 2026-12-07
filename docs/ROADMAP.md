# PASO Roadmap

The current release completes the core scope documented in the language reference and project checklist. The separate narrative development notes describe several more advanced ideas. They are recorded here as future work, not as current capabilities.

## Implemented core

- [x] Lexer and source diagnostics
- [x] AST and recursive-descent parser
- [x] Direct interpreter
- [x] Bytecode compiler and disassembler
- [x] Stack-based virtual machine
- [x] Variables, numeric/string/Boolean expressions, and I/O
- [x] Conditionals, repeat loops, and while loops
- [x] Functions, recursion, and local call frames
- [x] Built-ins and runtime error reporting
- [x] Examples, parity tests, documentation, and CI

## Possible future phases

### Data and memory model

- [ ] Heap-managed compound values and references
- [ ] Arrays, indexing, and nested arrays
- [ ] For-each iteration
- [ ] Mark-and-sweep garbage collection

### More expressive language constructs

- [ ] Pattern matching
- [ ] Algebraic data types and variant constructors
- [ ] Explicit immutability and mutable declarations
- [ ] Exception handling

### Larger programs and ecosystem

- [ ] Modules, namespaces, and imports
- [ ] A documented standard library for math, strings, and collections
- [ ] File I/O and package management

### Developer tooling and performance

- [ ] Interactive REPL
- [ ] Source formatter and linter
- [ ] Bytecode optimizer
- [ ] Serialized bytecode format
- [ ] JIT or native-code backend

Each future feature should have a written design, matching interpreter and VM behaviour, tests, and documentation before it is marked complete. A feature should not be described as implemented merely because it appears in a plan or narrative.
