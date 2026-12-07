# PASO Design Notes

## Design objective

PASO is intentionally a small, inspectable language. It aims to show how a language is built, rather than compete with general-purpose languages. The syntax is instruction-oriented (`save 5 to total`, `show total`) and uses explicit block terminators (`done`, `again`, and `end`).

## Main decisions

### One front end, two execution engines

The lexer and parser are shared by both execution paths. This isolates source-language rules from execution strategy. The interpreter demonstrates direct AST evaluation; the compiler and VM demonstrate bytecode generation and stack execution.

### Recursive-descent parsing

The grammar is split into methods by precedence level. The implementation is straightforward to read and extend, and parser errors can point to the current token's line and column.

### Dynamic values

Variables do not need declarations or type annotations. Runtime values include integers, floats, strings, Booleans, and the internal `none` return value. This removes a separate static type-checking phase and keeps the focus on parsing and execution.

### Stack-based bytecode

Most VM operations consume operands from the stack and push a result. This is easier to reason about than a register machine and makes each instruction's effect explicit. Jump targets are instruction indices in a human-readable in-memory instruction list.

### Explicit function frames

Every function call has a local frame and a saved return address. The interpreter models this with a scope stack and the VM models it with a call stack. Both permit recursion and global-variable reads. Writes inside functions are local.

### Labels for control flow

The compiler emits symbolic labels first and resolves them after code generation. Nested conditionals and loops therefore do not depend on hand-counted instruction offsets.

### Repeat loops use temporary bindings

A repeat loop evaluates its count once, converts it to an integer, and compares an internal counter against the stored limit. Compiler temporaries use the reserved `__paso_` prefix. This avoids relying on a shared operand-stack slot across nested loops.

## Trade-offs

PASO chooses clarity over optimization. It has no register allocator, JIT, garbage collector, module loader, or static type checker. Its built-ins are deliberately few. The bytecode is designed for learning and inspection, not long-term binary compatibility.

## Future directions (not currently implemented)

Possible extensions include arrays, a standard library, modules, pattern matching, a static type checker, a REPL, a formatter, bytecode optimizations, and a JIT. Any such extension should be specified and implemented in both execution engines before being described as supported.

## Further reading in this repository

- [Language Reference](docs/LANGUAGE_REFERENCE.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Bytecode Reference](docs/BYTECODE_REFERENCE.md)
- [Learning Guide](docs/LEARNING_GUIDE.md)
