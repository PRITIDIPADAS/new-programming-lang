# Learn How PASO Works

This guide follows a program from its first character to its final output. The best way to use it is to keep the source open, run the examples, and inspect the tokens, AST, and bytecode.

## Step 1: Write a source program

Create `first.paso`:

```paso
save 7 to left
save 5 to right
show left plus right
```

Run it:

```bash
python paso.py first.paso
```

PASO prints `12`. The source is a sequence of instructions. `save` assigns a value, and `show` prints an expression.

## Step 2: Observe lexical analysis

Run:

```bash
python paso.py first.paso --tokens
```

The lexer groups characters into tokens such as `SAVE`, `NUMBER`, `TO`, `IDENTIFIER`, and `EOF`. It discards whitespace and comments, while preserving line and column positions for errors.

A lexer does not decide whether the whole program makes sense. It only recognizes the pieces.

## Step 3: Observe parsing

Run:

```bash
python paso.py first.paso --ast
```

The parser combines tokens into an AST. The assignment becomes an `Assignment` node whose value is a `NumberLiteral`; the output becomes an `Output` node containing a `BinaryOp`.

The AST captures structure, not formatting. The spaces and comments in the original source are not needed for execution.

## Step 4: Follow interpretation

The interpreter visits AST nodes. It evaluates literal nodes to Python values, resolves variables through the current local scopes and global bindings, and evaluates binary operations. Statements perform actions such as updating a variable or writing output.

This path is called tree-walking interpretation because execution follows the tree directly.

## Step 5: Compile to bytecode

Run:

```bash
python paso.py first.paso --compile
```

The compiler translates each operation into stack instructions. The expression `left plus right` becomes a sequence that loads each variable and adds the values:

```text
LOAD 'left'
LOAD 'right'
ADD
OUTPUT
```

The compiler also turns conditionals and loops into jumps. Symbolic labels are converted into absolute instruction addresses after code generation.

## Step 6: Understand the virtual machine

The VM is a small abstract computer. It has an operand stack and an instruction pointer. Instructions push values, pop operands, calculate results, change the instruction pointer, call functions, or perform I/O.

Try:

```bash
python paso.py examples/factorial.paso --compile --verbose
```

Watch values move onto and off the stack as recursive calls execute. Compare the call instructions with the function addresses printed by the disassembler.

## Step 7: Compare both execution engines

Run:

```bash
python paso.py examples/loops.paso --both
```

The interpreter and VM should produce the same program output. A mismatch usually indicates that the interpreter and compiler/VM implement a feature differently. The automated test suite exists to catch these regressions.

## Step 8: Extend the language carefully

A safe order for a language extension is:

1. Write down its syntax and observable behaviour.
2. Add tokens if the lexer needs new words or symbols.
3. Add an AST representation and parser rule.
4. Implement the feature in the interpreter.
5. Implement equivalent bytecode generation and VM behaviour.
6. Add tests for normal cases, edge cases, nested use, and errors.
7. Add a runnable example and update the reference documentation.

For example, adding a `for` loop requires a clear decision about its bounds and iteration semantics, a parser representation, interpreter behaviour, compiler lowering, and tests for nested loops. Do not add a feature to only one execution engine.

## Core concepts demonstrated

- **Lexical analysis:** characters become tokens.
- **Parsing:** tokens become a syntax tree.
- **ASTs:** source structure is represented as data.
- **Interpretation:** AST nodes are evaluated directly.
- **Compilation:** AST nodes become lower-level instructions.
- **Bytecode:** a portable, abstract instruction set.
- **Virtual machines:** an instruction pointer and operand stack execute bytecode.
- **Control flow:** labels and jumps implement conditions and loops.
- **Function calls:** saved return addresses and local frames support recursion.
- **Testing:** both implementations are checked against the same expected behaviour.
