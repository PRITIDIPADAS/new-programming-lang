# PASO Implementation Architecture

PASO has one front end and two independent execution paths. The lexer and parser are shared; after the parser builds an AST, the program can be interpreted directly or compiled into stack bytecode for the virtual machine.

## 1. Front end

### Lexer (`lexer.py`)

The lexer scans the source one character at a time. It tracks a zero-based cursor internally and one-based line/column positions for diagnostics. It recognizes keywords, identifiers, numbers, strings, punctuation, arithmetic symbols, and comments. The output is a list of `Token` objects ending in `EOF`.

A token contains:

- `type`: a `TokenType` enum member.
- `value`: the associated literal or canonical keyword/operator value.
- `line` and `column`: where the token starts.

Comments are discarded by the lexer. This means they do not complicate the parser grammar.

### Parser (`parser.py`)

PASO uses recursive-descent parsing. Each precedence level has a method, from `logical_or()` down to `primary()`. This makes precedence visible in the code and avoids an external parser generator.

The parser produces dataclass instances from `ast_nodes.py`. Statements include assignment, output, input, conditionals, loops, functions, returns, and expression statements. Expressions include literals, variables, unary/binary operations, and calls.

The parser also enforces structural rules that are easier to diagnose before execution: function definitions must be top-level, `return` must be inside a function, function names are unique, and compiler-reserved identifiers cannot be used by programs.

## 2. AST interpreter (`interpreter.py`)

The interpreter is a visitor over AST node types. Each `visit_<Node>` method defines the behaviour of one syntax construct. An expression visitor returns a value; a statement visitor performs an action.

The interpreter maintains:

- A global variable dictionary.
- A stack of local dictionaries, one per active function call.
- A function table populated before main-program execution, allowing forward calls and recursion.
- Input/output callbacks, which make the runtime easy to test without changing language semantics.

A `return` raises an internal `ReturnException`. The function call handler catches it, extracts its value, and always removes the function's local scope. This is an implementation detail; PASO programs do not have a general exception statement.

## 3. Compiler (`compiler.py`)

The compiler visits the same AST and emits `BytecodeInstruction` objects. Instructions are human-readable objects with an opcode and optional operand.

Compilation has two major passes:

1. Compile top-level executable statements and emit `HALT`.
2. Append each function body and record the bytecode address at which that function begins.

Control-flow constructs emit symbolic labels as placeholders. Once every instruction has been emitted, the compiler walks the instruction stream, calculates concrete instruction addresses, and replaces label operands with integer jump targets.

A repeat loop uses compiler-generated local temporary names for its counter and its evaluated limit. These names use the reserved `__paso_` prefix. This design avoids leaving loop counters on the shared operand stack and allows nested repeat loops to work correctly.

## 4. Virtual machine (`vm.py`)

The VM executes the bytecode with an instruction pointer and operand stack. It also maintains:

- `global_variables`: bindings created by main-program code.
- `local_variables`: the currently active function's local frame, or `None` in main code.
- `call_stack`: return addresses and saved local frames for nested and recursive calls.

Most arithmetic instructions pop the right operand and then the left operand, compute a result, and push that result. Conditional jump instructions pop their condition. `CALL` removes the arguments, saves the current frame and return address, creates the callee frame, and jumps to the function address. `RETURN` restores the previous frame and places the return value on the operand stack.

The VM rejects stack underflow, undefined names, incorrect function arity, division by zero, invalid repeat counts, and malformed return execution.

## 5. Why two engines?

The direct interpreter is easier to inspect because the AST maps almost directly to runtime behaviour. The compiler/VM path makes lower-level concepts visible: operand stacks, jump targets, function addresses, and call frames. Running the same program through both engines provides a strong regression check: their captured outputs should match.

## 6. Development flow

When adding a feature:

1. Decide its syntax and semantics in the language reference.
2. Add or update tokens in the lexer, if new syntax is needed.
3. Add AST nodes and parser rules.
4. Implement the behaviour in the interpreter.
5. Add bytecode emission in the compiler.
6. Add VM instructions only when existing instructions cannot express the feature cleanly.
7. Add a regression test that runs through both engines.
8. Add or update an example and documentation.

The interpreter and VM should agree on values, scoping, error cases, and I/O conversion rules. Do not treat a passing smoke test as proof of parity; compare actual outputs and add tests for nested constructs and recursion.
