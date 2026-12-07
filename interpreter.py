"""Direct AST interpreter for PASO programs."""

import math
from typing import Any, Callable, Dict, List, Optional

from ast_nodes import *
from lexer import Lexer, LexerError
from parser import Parser, ParserError


class InterpreterError(Exception):
    """Raised when a PASO program fails during direct execution."""


class ReturnException(Exception):
    def __init__(self, value: Any):
        super().__init__("return")
        self.value = value


class Function:
    def __init__(self, name: str, parameters: List[str], body: List[Statement],
                 interpreter: "Interpreter"):
        self.name = name
        self.parameters = parameters
        self.body = body
        self.interpreter = interpreter

    def call(self, args: List[Any]) -> Any:
        if len(args) != len(self.parameters):
            raise InterpreterError(
                f"Function {self.name} expects {len(self.parameters)} arguments, got {len(args)}"
            )
        self.interpreter.push_scope()
        try:
            for name, value in zip(self.parameters, args):
                self.interpreter.set_variable(name, value)
            try:
                for statement in self.body:
                    self.interpreter.visit(statement)
            except ReturnException as result:
                return result.value
            return None
        finally:
            self.interpreter.pop_scope()


class Interpreter:
    """Evaluate PASO syntax directly from its abstract syntax tree."""

    def __init__(self, input_fn: Optional[Callable] = None,
                 output_fn: Optional[Callable] = None):
        self.global_variables: Dict[str, Any] = {}
        self.functions: Dict[str, Function] = {}
        self.scopes: List[Dict[str, Any]] = []
        self.input_fn = input_fn or input
        self.output_fn = output_fn or print
        self.native_functions = {
            "abs": (1, self.native_abs),
            "len": (1, self.native_len),
            "max": (2, self.native_max),
            "min": (2, self.native_min),
        }

    def push_scope(self) -> None:
        self.scopes.append({})

    def pop_scope(self) -> None:
        if self.scopes:
            self.scopes.pop()

    def get_variable(self, name: str) -> Any:
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        if name in self.global_variables:
            return self.global_variables[name]
        raise InterpreterError(f"Undefined variable: {name}")

    def set_variable(self, name: str, value: Any) -> None:
        if self.scopes:
            self.scopes[-1][name] = value
        else:
            self.global_variables[name] = value

    def define_function(self, definition: FunctionDef) -> None:
        if definition.name in self.native_functions:
            raise InterpreterError(
                f"Function name {definition.name!r} is reserved for a built-in function"
            )
        self.functions[definition.name] = Function(
            definition.name, definition.parameters, definition.body, self
        )

    def visit(self, node: ASTNode) -> Any:
        visitor = getattr(self, f"visit_{type(node).__name__}", self.generic_visit)
        return visitor(node)

    def generic_visit(self, node: ASTNode) -> Any:
        raise InterpreterError(f"No interpreter rule for {type(node).__name__}")

    def visit_Program(self, program: Program) -> None:
        # Register definitions first so forward references and mutual calls work.
        for statement in program.statements:
            if isinstance(statement, FunctionDef):
                self.define_function(statement)
        for statement in program.statements:
            if not isinstance(statement, FunctionDef):
                self.visit(statement)

    def visit_NumberLiteral(self, node: NumberLiteral):
        return node.value

    def visit_StringLiteral(self, node: StringLiteral):
        return node.value

    def visit_BooleanLiteral(self, node: BooleanLiteral):
        return node.value

    def visit_Variable(self, node: Variable):
        return self.get_variable(node.name)

    def visit_BinaryOp(self, node: BinaryOp):
        left = self.visit(node.left)
        # Logical operators short-circuit and always return Boolean values.
        if node.operator == "and":
            return bool(left) and bool(self.visit(node.right))
        if node.operator == "or":
            return bool(left) or bool(self.visit(node.right))
        right = self.visit(node.right)
        try:
            if node.operator == "plus":
                if isinstance(left, str) or isinstance(right, str):
                    return str(left) + str(right)
                return left + right
            if node.operator == "minus":
                return left - right
            if node.operator == "times":
                return left * right
            if node.operator == "over":
                if right == 0:
                    raise InterpreterError("Division by zero")
                return left / right
            if node.operator == "div":
                if right == 0:
                    raise InterpreterError("Division by zero")
                return int(left // right)
            if node.operator == "above":
                return left > right
            if node.operator == "below":
                return left < right
            if node.operator == "equals":
                return left == right
        except InterpreterError:
            raise
        except (TypeError, ValueError, OverflowError) as exc:
            raise InterpreterError(f"Invalid operands for {node.operator}: {exc}") from exc
        raise InterpreterError(f"Unknown operator: {node.operator}")

    def visit_UnaryOp(self, node: UnaryOp):
        value = self.visit(node.operand)
        if node.operator == "-":
            try:
                return -value
            except TypeError as exc:
                raise InterpreterError(f"Unary minus expects a number: {exc}") from exc
        if node.operator == "not":
            return not value
        raise InterpreterError(f"Unknown unary operator: {node.operator}")

    def visit_FunctionCall(self, node: FunctionCall):
        args = [self.visit(argument) for argument in node.arguments]
        if node.name in self.native_functions:
            arity, native = self.native_functions[node.name]
            if len(args) != arity:
                raise InterpreterError(
                    f"Built-in {node.name} expects {arity} argument(s), got {len(args)}"
                )
            try:
                return native(*args)
            except (TypeError, ValueError) as exc:
                raise InterpreterError(f"{node.name}(): {exc}") from exc
        function = self.functions.get(node.name)
        if function is None:
            raise InterpreterError(f"Undefined function: {node.name}")
        return function.call(args)

    def visit_ExpressionStatement(self, node: ExpressionStatement):
        self.visit(node.expression)

    def visit_Assignment(self, node: Assignment) -> None:
        self.set_variable(node.variable, self.visit(node.value))

    def visit_Output(self, node: Output) -> None:
        self.output_fn(self.visit(node.expression))

    def visit_Input(self, node: Input) -> None:
        prompt = self.visit(node.prompt)
        raw = self.input_fn(str(prompt))
        try:
            value = float(raw) if "." in raw else int(raw)
        except ValueError:
            value = raw
        self.set_variable(node.variable, value)

    def visit_Conditional(self, node: Conditional) -> None:
        branch = node.if_branch if self.visit(node.condition) else node.else_branch
        if branch:
            for statement in branch:
                self.visit(statement)

    def visit_RepeatLoop(self, node: RepeatLoop) -> None:
        raw_count = self.visit(node.count)
        if isinstance(raw_count, bool) or not isinstance(raw_count, (int, float)):
            raise InterpreterError("repeat count must be a number")
        if not math.isfinite(raw_count):
            raise InterpreterError("repeat count must be finite")
        count = int(raw_count)
        for _ in range(max(0, count)):
            for statement in node.body:
                self.visit(statement)

    def visit_WhileLoop(self, node: WhileLoop) -> None:
        while self.visit(node.condition):
            for statement in node.body:
                self.visit(statement)

    def visit_FunctionDef(self, node: FunctionDef) -> None:
        # Definitions are registered in visit_Program before execution starts.
        return None

    def visit_Return(self, node: Return) -> None:
        raise ReturnException(self.visit(node.expression))

    @staticmethod
    def native_abs(value):
        return abs(value)

    @staticmethod
    def native_len(value):
        if not isinstance(value, str):
            raise TypeError("expects a string")
        return len(value)

    @staticmethod
    def native_max(left, right):
        return max(left, right)

    @staticmethod
    def native_min(left, right):
        return min(left, right)

    def run(self, code: str) -> None:
        tokens = Lexer(code).tokenize()
        tree = Parser(tokens).parse()
        self.visit(tree)


def interpret(code: str) -> None:
    Interpreter().run(code)
