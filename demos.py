"""Runnable PASO demonstrations.

Usage:
    python demos.py             # run every demo with the interpreter
    python demos.py vm          # run every demo with the bytecode VM
    python demos.py compare     # compare both engines on each demo
"""

import argparse
from typing import List, Tuple

from compiler import compile_code
from interpreter import Interpreter
from vm import run_vm


DEMOS: List[Tuple[str, str]] = [
    ("Hello World", '''
show "Hello, PASO!"
show "A language you can inspect from source to VM."
'''),
    ("Arithmetic", '''
save 15 to a
save 4 to b
show a plus b
show a minus b
show a times b
show a over b
show a div b
show 2 plus 3 times 4
'''),
    ("Factorial", '''
func factorial(n)
  when n below 2 then
    return 1
  done
  return n times factorial(n minus 1)
end
show factorial(6)
'''),
    ("Fibonacci", '''
func fibonacci(n)
  when n below 2 then
    return n
  done
  return fibonacci(n minus 1) plus fibonacci(n minus 2)
end
save 0 to index
while index below 10 do
  show fibonacci(index)
  save index plus 1 to index
done
'''),
    ("FizzBuzz", '''
save 1 to i
while i below 21 do
  save i div 3 to quotient3
  save quotient3 times 3 to multiple3
  save i div 5 to quotient5
  save quotient5 times 5 to multiple5
  when i equals multiple3 and i equals multiple5 then
    show "FizzBuzz"
  else
    when i equals multiple3 then
      show "Fizz"
    else
      when i equals multiple5 then
        show "Buzz"
      else
        show i
      done
    done
  done
  save i plus 1 to i
done
'''),
    ("Strings", '''
save "PASO" to language
show "Programming " plus "language: " plus language
show "Line one\\nLine two"
show len("language")
'''),
    ("Built-ins", '''
show abs(-14)
show len("virtual machine")
show max(10, 20)
show min(10, 20)
'''),
    ("Nested Loops", '''
save 1 to row
repeat 3
  save 1 to column
  repeat 2
    show row times 10 plus column
    save column plus 1 to column
  again
  save row plus 1 to row
again
'''),
    ("Power Function", '''
func power(base, exponent)
  save 1 to result
  save 0 to index
  while index below exponent do
    save result times base to result
    save index plus 1 to index
  done
  return result
end
show power(2, 5)
show power(3, 4)
'''),
    ("Comprehensive", '''
save 10 to x
save 5 to y
show "Arithmetic:"
show x plus y
show x minus y
show x times y
show x over y
when x above y then
  show "x is greater than y"
else
  show "x is not greater than y"
done
save 0 to index
while index below 3 do
  show index
  save index plus 1 to index
done
func square(n)
  return n times n
end
show square(7)
'''),
]


def execute(name: str, source: str, engine: str):
    output = []
    if engine == "interpreter":
        Interpreter(output_fn=lambda value: output.append(str(value))).run(source)
    elif engine == "vm":
        bytecode, functions = compile_code(source)
        run_vm(bytecode, functions, output_fn=lambda value: output.append(str(value)))
    else:
        raise ValueError(f"Unknown execution engine: {engine}")
    return output


def run_demonstration(name: str, source: str, engine: str = "interpreter"):
    print("=" * 72)
    print(f"{name} — {engine}")
    print("=" * 72)
    print(source.strip())
    print("\nOutput:")
    for line in execute(name, source, engine):
        print(f"  {line}")
    print()


def compare_execution_modes():
    failures = []
    for name, source in DEMOS:
        interpreted = execute(name, source, "interpreter")
        compiled = execute(name, source, "vm")
        if interpreted == compiled:
            print(f"{name}: MATCH")
        else:
            failures.append(name)
            print(f"{name}: MISMATCH")
            print(f"  interpreter: {interpreted!r}")
            print(f"  VM:          {compiled!r}")
    if failures:
        raise SystemExit(f"Output parity failed for: {', '.join(failures)}")
    print(f"\nAll {len(DEMOS)} demonstration programs match.")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run PASO demonstration programs.")
    parser.add_argument("mode", nargs="?", choices=("interpreter", "vm", "compare"),
                        default="interpreter")
    args = parser.parse_args(argv)
    if args.mode == "compare":
        compare_execution_modes()
    else:
        for name, source in DEMOS:
            run_demonstration(name, source, args.mode)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
