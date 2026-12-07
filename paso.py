"""Command-line interface for the PASO programming language."""

import argparse
import sys
from pathlib import Path

from compiler import BytecodeInstruction, CompilerError, compile_code
from interpreter import Interpreter, InterpreterError
from lexer import Lexer, LexerError
from parser import Parser, ParserError
from vm import VMError, run_vm

__version__ = "1.0.0"


def read_source(filename: str) -> str:
    try:
        return Path(filename).read_text(encoding="utf-8")
    except OSError as exc:
        raise OSError(f"Cannot read {filename!r}: {exc}") from exc


def disassemble(bytecode, functions):
    if functions:
        print("Functions:")
        for name, (address, parameters) in functions.items():
            print(f"  {name}({', '.join(parameters)}) -> {address}")
    print("Bytecode:")
    for index, instruction in enumerate(bytecode):
        print(f"  {index:04d}  {instruction}")


def main(argv=None):
    argument_parser = argparse.ArgumentParser(
        prog="paso",
        description="Run, inspect, and compile PASO source files.",
        epilog=(
            "Examples:\n"
            "  python paso.py examples/hello.paso\n"
            "  python paso.py examples/factorial.paso --compile\n"
            "  python paso.py examples/loops.paso --both\n"
            "  python paso.py program.paso --tokens\n"
            "  python paso.py program.paso --ast"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    argument_parser.add_argument("file", nargs="?", help="PASO source file")
    modes = argument_parser.add_mutually_exclusive_group()
    modes.add_argument("--compile", "-c", action="store_true", help="compile and run on the PASO VM")
    modes.add_argument("--both", "-b", action="store_true", help="run with interpreter and compiler/VM")
    modes.add_argument("--tokens", action="store_true", help="print lexer tokens")
    modes.add_argument("--ast", action="store_true", help="print the parsed abstract syntax tree")
    modes.add_argument("--check", action="store_true", help="check syntax without executing")
    argument_parser.add_argument("--verbose", "-v", action="store_true", help="trace VM instructions")
    argument_parser.add_argument("--version", action="version", version=f"PASO {__version__}")
    args = argument_parser.parse_args(argv)

    if not args.file:
        argument_parser.error("a PASO source file is required")
    if args.verbose and not (args.compile or args.both):
        argument_parser.error("--verbose is available only with --compile or --both")

    try:
        source = read_source(args.file)
        tokens = Lexer(source).tokenize()
        if args.tokens:
            for token in tokens:
                print(token)
            return 0

        tree = Parser(tokens).parse()
        if args.ast:
            print(tree)
            for statement in tree.statements:
                print(f"  {statement!r}")
            return 0
        if args.check:
            print(f"Syntax OK: {args.file}")
            return 0

        if args.both:
            print("=== INTERPRETER ===")
            Interpreter().visit(tree)
            print("\n=== COMPILER + VIRTUAL MACHINE ===")
            bytecode, functions = compile_code(source)
            disassemble(bytecode, functions)
            print("\nExecution:")
            run_vm(bytecode, functions, verbose=args.verbose)
        elif args.compile:
            bytecode, functions = compile_code(source)
            disassemble(bytecode, functions)
            print("\nExecution:")
            run_vm(bytecode, functions, verbose=args.verbose)
        else:
            Interpreter().visit(tree)
        return 0

    except (LexerError, ParserError, InterpreterError, CompilerError, VMError, OSError, EOFError) as exc:
        print(f"PASO Error: {exc}", file=sys.stderr)
        return 1
    except (ArithmeticError, TypeError, ValueError) as exc:
        print(f"PASO Runtime Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
