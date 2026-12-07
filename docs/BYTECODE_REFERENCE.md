# PASO Bytecode Reference

PASO bytecode is a list of human-readable instructions. It is an in-memory teaching format, not a serialized binary file format. Jump targets are absolute instruction indices, not byte offsets.

## Instruction shape

A `BytecodeInstruction` contains an opcode string and an optional operand. For example:

```text
PUSH 5
STORE 'x'
LOAD 'x'
PUSH 2
MUL
OUTPUT
HALT
```

## Stack conventions

- The right-hand operand of a binary instruction is popped first.
- The left-hand operand is popped second.
- The operation result is pushed.
- `STORE`, `OUTPUT`, and conditional jumps consume the top stack item.
- `CALL` consumes its arguments and pushes one return value.
- A correctly compiled top-level program reaches `HALT` with an empty operand stack.

For `save 5 plus 2 to total`, the compiler emits:

```text
PUSH 5
PUSH 2
ADD
STORE 'total'
```

Stack evolution:

| Instruction | Stack after instruction |
|---|---|
| `PUSH 5` | `[5]` |
| `PUSH 2` | `[5, 2]` |
| `ADD` | `[7]` |
| `STORE 'total'` | `[]` and `total = 7` |

## Opcodes

| Opcode | Operand | Stack effect | Purpose |
|---|---|---|---|
| `PUSH` | value | `[] → [value]` | Push a literal or `none`. |
| `POP` | — | `[value] → []` | Discard the top value. |
| `DUP` | — | `[value] → [value, value]` | Duplicate the top value. |
| `LOAD` | variable name | `[] → [value]` | Read a local/global variable or built-in function reference. |
| `STORE` | variable name | `[value] → []` | Store in the current function frame or global scope. |
| `TO_INT` | — | `[number] → [integer]` | Convert a finite repeat count to an integer. |
| `ADD` | — | `[left, right] → [result]` | Numeric addition or string concatenation. |
| `SUB` | — | `[left, right] → [result]` | Subtraction. |
| `MUL` | — | `[left, right] → [result]` | Multiplication. |
| `DIV` | — | `[left, right] → [result]` | True division. |
| `IDIV` | — | `[left, right] → [result]` | Floor division, converted to integer. |
| `EQ` | — | `[left, right] → [bool]` | Equality. |
| `LT` | — | `[left, right] → [bool]` | Less-than comparison. |
| `GT` | — | `[left, right] → [bool]` | Greater-than comparison. |
| `AND` | — | `[left, right] → [bool]` | Boolean conjunction. |
| `OR` | — | `[left, right] → [bool]` | Boolean disjunction. |
| `NOT` | — | `[value] → [bool]` | Logical negation. |
| `JUMP` | target index | unchanged | Unconditional jump. |
| `JUMP_IF_FALSE` | target index | `[condition] → []` | Jump when condition is false-like. |
| `JUMP_IF_TRUE` | target index | `[condition] → []` | Jump when condition is true-like. |
| `CALL` | `(name, arity)` | args → `[return value]` | Call a built-in or user function. |
| `RETURN` | — | `[value] → []` in callee | Return to saved call address and push value in caller. |
| `OUTPUT` | — | `[value] → []` | Print a value with a newline. |
| `INPUT` | variable name | `[prompt] → []` | Read and store one input value. |
| `HALT` | — | unchanged | Stop main-program execution. |
| `NOP` | — | unchanged | No operation; reserved for experiments. |

The compiler may emit conditional jumps for `and` and `or` rather than the `AND` and `OR` opcodes so that right-hand expressions are short-circuited.

## Function calling convention

For a function call `combine(2, 7)`, arguments are evaluated and pushed in reverse order. The top of the stack is therefore the first argument when `CALL` starts popping arguments.

`CALL ('combine', 2)` saves:

- The address of the instruction after the call.
- The currently active local frame (or the absence of one in main code).

It then creates a new frame containing the parameters and jumps to the function's first instruction. `RETURN` restores the saved frame and address.

## Control flow

A conditional is compiled into a condition followed by `JUMP_IF_FALSE`. An `else` branch adds an unconditional jump over the else body. Loops use a backward `JUMP` to their condition label. Labels are resolved after all functions and statements have been emitted.

The disassembler prints the final bytecode with numeric instruction indices. Use `python paso.py file.paso --compile` to inspect the output and `--verbose` to trace execution.
