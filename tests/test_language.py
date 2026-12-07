"""Behavioural tests shared by the PASO interpreter and bytecode VM."""

import unittest
from pathlib import Path

from compiler import compile_code
from interpreter import Interpreter, InterpreterError
from lexer import Lexer, LexerError, TokenType
from parser import Parser, ParserError
from vm import VMError, run_vm

ROOT = Path(__file__).resolve().parents[1]


def execute_interpreter(source, inputs=()):
    output = []
    input_values = iter(inputs)
    interpreter = Interpreter(
        input_fn=lambda prompt: next(input_values),
        output_fn=lambda value: output.append(str(value)),
    )
    interpreter.run(source)
    return output


def execute_vm(source, inputs=()):
    output = []
    input_values = iter(inputs)
    bytecode, functions = compile_code(source)
    run_vm(
        bytecode,
        functions,
        input_fn=lambda prompt: next(input_values),
        output_fn=lambda value: output.append(str(value)),
    )
    return output


class LexerTests(unittest.TestCase):
    def test_keywords_and_symbol_aliases(self):
        tokens = Lexer("save 2 + 3 * 4 to result // comment\nshow result").tokenize()
        values = [(token.type, token.value) for token in tokens]
        self.assertIn((TokenType.PLUS, "plus"), values)
        self.assertIn((TokenType.TIMES, "times"), values)
        self.assertEqual(values[-1][0], TokenType.EOF)

    def test_comments_and_escaped_strings(self):
        tokens = Lexer('/* block\ncomment */ show "line\\nnext" // tail').tokenize()
        self.assertEqual(tokens[1].type, TokenType.STRING)
        self.assertEqual(tokens[1].value, "line\nnext")

    def test_unterminated_strings_and_comments(self):
        with self.assertRaises(LexerError):
            Lexer('show "unfinished').tokenize()
        with self.assertRaises(LexerError):
            Lexer("/* unfinished").tokenize()


class ParserTests(unittest.TestCase):
    def test_precedence_and_parentheses(self):
        tree = Parser(Lexer("show 2 plus 3 times (4 minus 1)").tokenize()).parse()
        expression = tree.statements[0].expression
        self.assertEqual(expression.operator, "plus")
        self.assertEqual(expression.right.operator, "times")

    def test_return_requires_function(self):
        with self.assertRaises(ParserError):
            Parser(Lexer("return 5").tokenize()).parse()

    def test_duplicate_function_and_reserved_names_are_rejected(self):
        duplicate = "func same()\n return 1\nend\nfunc same()\n return 2\nend"
        reserved = "func len(value)\n return value\nend"
        with self.assertRaises(ParserError):
            Parser(Lexer(duplicate).tokenize()).parse()
        with self.assertRaises(ParserError):
            Parser(Lexer(reserved).tokenize()).parse()

    def test_nested_function_definition_is_rejected(self):
        source = "when true then\nfunc inner()\n return 1\nend\ndone"
        with self.assertRaises(ParserError):
            Parser(Lexer(source).tokenize()).parse()


class ExecutionParityTests(unittest.TestCase):
    def assert_both(self, source, expected, inputs=()):
        self.assertEqual(execute_interpreter(source, inputs), expected)
        self.assertEqual(execute_vm(source, inputs), expected)

    def test_every_example_runs_identically(self):
        for path in sorted((ROOT / "examples").glob("*.paso")):
            with self.subTest(example=path.name):
                if path.name == "input.paso":
                    # The shipped input demo asks for two values; use deterministic input.
                    source = path.read_text(encoding="utf-8")
                    self.assertEqual(
                        execute_interpreter(source, ("Ada", "18", "21")),
                        execute_vm(source, ("Ada", "18", "21")),
                    )
                else:
                    source = path.read_text(encoding="utf-8")
                    self.assertEqual(execute_interpreter(source), execute_vm(source))

    def test_nested_repeat_and_while_loops(self):
        source = '''
save 1 to row
repeat 3
  save 1 to column
  repeat 2
    show row times 10 plus column
    save column plus 1 to column
  again
  save row plus 1 to row
again
'''
        self.assert_both(source, ["11", "12", "21", "22", "31", "32"])

    def test_unary_negation_and_symbol_operators(self):
        self.assert_both("show -5 + 3 * 4\nshow -(2 + 3)\n", ["7", "-5"])

    def test_multiple_functions_recursion_and_global_reads(self):
        source = '''
save 10 to base
func add(a, b)
  return a plus b
end
func factorial(n)
  when n below 2 then
    return 1
  done
  return n times factorial(n minus 1)
end
func include_base(value)
  save value plus base to local_value
  return local_value
end
show add(3, 4)
show factorial(6)
show include_base(5)
show base
'''
        self.assert_both(source, ["7", "720", "15", "10"])

    def test_short_circuit_logic(self):
        source = '''
func side_effect()
  show "should not appear"
  return true
end
show false and side_effect()
show true or side_effect()
show not false
'''
        self.assert_both(source, ["False", "True", "True"])

    def test_builtins(self):
        self.assert_both(
            'show abs(-7)\nshow len("paso")\nshow max(3, 9)\nshow min(3, 9)\n',
            ["7", "4", "9", "3"],
        )

    def test_input(self):
        self.assert_both('ask "Name? " to name\nask "Age? " to age\nshow "Hello " plus name\nshow age plus 1\n',
                         ["Hello Ada", "19"], inputs=("Ada", "18"))

    def test_expression_statement_is_supported(self):
        self.assert_both("save 4 to n\nabs(-n)\nshow n\n", ["4"])

    def test_mutual_recursion_and_multiple_function_addresses(self):
        source = '''
func is_even(n)
  when n equals 0 then
    return true
  done
  return is_odd(n minus 1)
end
func is_odd(n)
  when n equals 0 then
    return false
  done
  return is_even(n minus 1)
end
show is_even(8)
show is_odd(7)
'''
        self.assert_both(source, ["True", "True"])

    def test_user_variables_cannot_collide_with_compiler_labels(self):
        source = """
save 41 to else_0
save 1 to loop_start_0
show else_0 plus loop_start_0
"""
        self.assert_both(source, ["42"])

    def test_compiler_temporary_names_are_reserved(self):
        with self.assertRaises(ParserError):
            Parser(Lexer("save 1 to __paso_repeat_counter_0").tokenize()).parse()
        with self.assertRaises(ParserError):
            Parser(Lexer("show __paso_internal").tokenize()).parse()

    def test_repeat_count_expression_is_evaluated_once(self):
        source = '''
func loop_count()
  show "count evaluated"
  return 2
end
repeat loop_count()
  show "body"
again
'''
        self.assert_both(source, ["count evaluated", "body", "body"])

    def test_function_arity_is_checked(self):
        source = "func add(a, b)\n return a plus b\nend\nshow add(1)"
        with self.assertRaises(InterpreterError):
            execute_interpreter(source)
        with self.assertRaises(VMError):
            execute_vm(source)

    def test_division_by_zero_is_reported(self):
        with self.assertRaises(InterpreterError):
            execute_interpreter("show 1 over 0")
        with self.assertRaises(VMError):
            execute_vm("show 1 over 0")


if __name__ == "__main__":
    unittest.main()
