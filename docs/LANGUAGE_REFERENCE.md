# PASO Language Reference

This document defines the syntax and behaviour implemented by the current PASO interpreter and compiler.

## 1. Source files and lexical rules

PASO source files use the `.paso` extension and UTF-8 encoding. Whitespace separates tokens; newlines are not statement terminators. Statements are recognized by their leading keywords and expression boundaries.

Identifiers begin with a letter or underscore and continue with letters, digits, or underscores. Keywords are case-insensitive; identifiers are case-sensitive. The prefix `__paso_` is reserved for compiler-generated temporary names.

### Comments

```paso
// A single-line comment

/* A block comment
   that can span multiple lines. */
```

An unterminated block comment is a lexical error.

### Strings

Both single and double quotes are accepted:

```paso
show "Hello"
show 'PASO'
show "First line\nSecond line"
```

Supported escapes are `\\`, `\"`, `\'`, `\n`, `\r`, and `\t`.

### Literals and values

| Kind | Examples | Notes |
|---|---|---|
| Integer | `0`, `42`, `-8` | Signed through unary minus. |
| Float | `3.14`, `0.5` | Decimal point requires digits on both sides. |
| String | `"hello"` | Immutable text value. |
| Boolean | `true`, `false` | Case-insensitive keywords. |

Variables are dynamically typed. There are no declaration statements; `save expression to name` creates or replaces a binding.

## 2. Statements

### Assignment

```paso
save 5 to score
save score plus 10 to score
```

### Output

```paso
show "Score: " plus score
```

Each `show` writes one value followed by a newline.

### Input

```paso
ask "Enter a number: " to amount
```

`ask` evaluates its prompt, reads one line, then converts it to an integer or float when possible. Other input remains a string.

### Conditional

```paso
when score above 50 then
  show "pass"
else
  show "try again"
done
```

The `else` branch is optional. Nest another `when` inside `else` to express an else-if chain. Conditions use Python-like truthiness: zero, an empty string, and `false` are false-like; other values are true-like.

### Repeat loop

```paso
repeat 4
  show "again"
again
```

The count expression is evaluated once before the first iteration and converted to an integer by truncating toward zero. A negative count runs zero iterations.

### While loop

```paso
save 0 to i
while i below 4 do
  show i
  save i plus 1 to i
done
```

The condition is evaluated before each iteration.

### Functions and return values

```paso
func multiply(a, b)
  return a times b
end

show multiply(6, 7)
```

Functions are declared at the top level. They may be called before their textual definition, call other functions, and recurse. Parameter names must be unique. A function that reaches its end without an explicit `return` returns `none` internally.

`return expression` is valid only inside a function. Function calls must supply exactly the declared number of arguments.

### Expression statements

An expression may appear on its own line. It is evaluated and its result is discarded:

```paso
abs(-12)
```

This is useful when a function call is used only for its side effect.

## 3. Operators and precedence

From highest to lowest precedence:

| Precedence | Operators | Meaning | Associativity |
|---:|---|---|---|
| 1 | unary `-`, `not` | Numeric negation, logical negation | Right |
| 2 | `times`, `over`, `div`; `*`, `/` | Multiplication, true division, floor division | Left |
| 3 | `plus`, `minus`; `+`, `-` | Addition/concatenation, subtraction | Left |
| 4 | `above`, `below`, `equals` | Greater than, less than, equality | Left |
| 5 | `and` | Logical conjunction | Left, short-circuit |
| 6 | `or` | Logical disjunction | Left, short-circuit |

Examples:

```paso
show 2 plus 3 times 4       // 14
show (2 plus 3) times 4    // 20
show 9 over 2              // 4.5
show 9 div 2               // 4
show 4 above 1 and true    // true
```

`plus` concatenates if either operand is a string; the other operand is converted to text. Otherwise it performs numeric addition. Logical `and` and `or` short-circuit and produce Boolean values.

There is no modulo operator. Integer remainder can be calculated as `a minus (a div b) times b` for suitable positive integer operands.

## 4. Built-in functions

| Function | Arity | Behaviour |
|---|---:|---|
| `abs(value)` | 1 | Absolute value. |
| `len(text)` | 1 | Number of characters in a string. |
| `max(left, right)` | 2 | Greater of two comparable values. |
| `min(left, right)` | 2 | Lesser of two comparable values. |

These names are reserved and cannot be redefined by user functions.

## 5. Variable scope

The main program stores variables in global scope. Functions receive a fresh local scope for each call. A function can read a global variable when no local variable with that name exists. Assignments inside a function always create or update a local binding; they do not mutate a global binding. There is no block scope for `when`, `while`, or `repeat` bodies.

Example:

```paso
save 10 to base
func add_base(value)
  save value plus base to answer
  return answer
end
show add_base(5) // 15
show base         // 10
```

## 6. Errors

- **Lexical errors**: unknown characters, unterminated strings, unterminated block comments.
- **Parse errors**: missing block terminators, unexpected tokens, duplicate functions, nested function definitions, or `return` outside a function.
- **Runtime errors**: undefined variables/functions, incorrect argument counts, invalid operand types, invalid repeat counts, or division by zero.

Errors include the source line and column when the lexer or parser has that information. The CLI exits with a non-zero status when a program fails.

## 7. Grammar (EBNF)

The grammar below describes the implemented surface syntax. Repetition and optional parts use the usual EBNF notation.

```ebnf
program          = { statement | function_definition } ;
function_definition = "func", identifier, "(", [ parameters ], ")",
                      { statement }, "end" ;
parameters       = identifier, { ",", identifier } ;
statement        = assignment | output | input | conditional | repeat_loop
                 | while_loop | return_statement | expression_statement ;
assignment       = "save", expression, "to", identifier ;
output           = "show", expression ;
input            = "ask", expression, "to", identifier ;
conditional      = "when", expression, "then", { statement },
                    [ "else", { statement } ], "done" ;
repeat_loop      = "repeat", expression, { statement }, "again" ;
while_loop       = "while", expression, "do", { statement }, "done" ;
return_statement = "return", expression ;
expression_statement = expression ;
expression       = logical_or ;
logical_or       = logical_and, { "or", logical_and } ;
logical_and      = comparison, { "and", comparison } ;
comparison       = additive, { ("above" | "below" | "equals"), additive } ;
additive         = multiplicative, { ("plus" | "minus" | "+" | "-"), multiplicative } ;
multiplicative   = unary, { ("times" | "over" | "div" | "*" | "/"), unary } ;
unary            = [ "not" | "-" ], unary | primary ;
primary          = number | string | "true" | "false" | identifier
                 | function_call | "(", expression, ")" ;
function_call    = identifier, "(", [ arguments ], ")" ;
arguments        = expression, { ",", expression } ;
```

Semantic restrictions supplement the grammar: function definitions are top-level only, `return` must be inside a function, and built-in names and `__paso_` identifiers are reserved.

## 8. Deliberate limitations

The current language does not implement arrays, maps, user-defined types, classes, modules/imports, exceptions, `break`/`continue`, file or network access, a JIT, or native machine-code generation. It has a small built-in set and no package manager. Those features are potential future work, not part of the current implementation.
