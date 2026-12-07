"""Compiler from PASO abstract syntax trees to stack bytecode."""

import math
from typing import Any, Dict, List, Tuple

from ast_nodes import *
from lexer import Lexer
from parser import Parser


class CompilerError(Exception):
    """Raised when an AST cannot be compiled to PASO bytecode."""


class BytecodeInstruction:
    # Stack and value operations
    PUSH = "PUSH"
    POP = "POP"
    DUP = "DUP"
    LOAD = "LOAD"
    STORE = "STORE"
    TO_INT = "TO_INT"

    # Arithmetic, comparison, and logic
    ADD = "ADD"
    SUB = "SUB"
    MUL = "MUL"
    DIV = "DIV"
    IDIV = "IDIV"
    EQ = "EQ"
    LT = "LT"
    GT = "GT"
    AND = "AND"
    OR = "OR"
    NOT = "NOT"

    # Control flow and functions
    JUMP = "JUMP"
    JUMP_IF_FALSE = "JUMP_IF_FALSE"
    JUMP_IF_TRUE = "JUMP_IF_TRUE"
    CALL = "CALL"
    RETURN = "RETURN"

    # Input/output and process control
    OUTPUT = "OUTPUT"
    INPUT = "INPUT"
    HALT = "HALT"
    NOP = "NOP"

    def __init__(self, opcode: str, operand: Any = None):
        self.opcode = opcode
        self.operand = operand

    def __str__(self):
        if self.operand is not None or self.opcode == self.PUSH:
            return f"{self.opcode} {self.operand!r}"
        return self.opcode

    def __repr__(self):
        return f"BytecodeInstruction({self.opcode!r}, {self.operand!r})"


class Compiler:
    def __init__(self):
        self.instructions: List[Any] = []
        self.functions: Dict[str, Tuple[int, List[str]]] = {}
        self.label_counter = 0
        self.repeat_counter = 0

    def new_label(self, prefix="label") -> str:
        label = f"{prefix}_{self.label_counter}"
        self.label_counter += 1
        return label

    def emit(self, opcode: str, operand: Any = None):
        self.instructions.append(BytecodeInstruction(opcode, operand))

    def emit_label(self, label: str):
        self.instructions.append((label,))

    def instruction_count(self) -> int:
        return sum(isinstance(item, BytecodeInstruction) for item in self.instructions)

    def compile(self, program: Program):
        definitions = [stmt for stmt in program.statements if isinstance(stmt, FunctionDef)]
        names = [definition.name for definition in definitions]
        if len(names) != len(set(names)):
            raise CompilerError("Function names must be unique")
        if set(names) & {"abs", "len", "max", "min"}:
            conflict = sorted(set(names) & {"abs", "len", "max", "min"})[0]
            raise CompilerError(f"Function name {conflict!r} is reserved for a built-in")

        for statement in program.statements:
            if not isinstance(statement, FunctionDef):
                self.visit(statement)
        self.emit(BytecodeInstruction.HALT)

        # Each function gets the address at which its own body begins.
        for definition in definitions:
            self.functions[definition.name] = (self.instruction_count(), definition.parameters)
            for statement in definition.body:
                self.visit(statement)
            self.emit(BytecodeInstruction.PUSH, None)
            self.emit(BytecodeInstruction.RETURN)

        return self.resolve_labels()

    def resolve_labels(self):
        addresses = {}
        address = 0
        for item in self.instructions:
            if isinstance(item, tuple):
                addresses[item[0]] = address
            else:
                address += 1

        bytecode = []
        for item in self.instructions:
            if not isinstance(item, BytecodeInstruction):
                continue
            operand = item.operand
            if (item.opcode in (BytecodeInstruction.JUMP, BytecodeInstruction.JUMP_IF_FALSE,
                                BytecodeInstruction.JUMP_IF_TRUE)
                    and isinstance(operand, str) and operand in addresses):
                operand = addresses[operand]
            bytecode.append(BytecodeInstruction(item.opcode, operand))
        return bytecode, self.functions

    def visit(self, node: ASTNode):
        visitor = getattr(self, f"visit_{type(node).__name__}", self.generic_visit)
        visitor(node)

    def generic_visit(self, node: ASTNode):
        raise CompilerError(f"No compiler rule for {type(node).__name__}")

    def visit_NumberLiteral(self, node: NumberLiteral):
        self.emit(BytecodeInstruction.PUSH, node.value)

    def visit_StringLiteral(self, node: StringLiteral):
        self.emit(BytecodeInstruction.PUSH, node.value)

    def visit_BooleanLiteral(self, node: BooleanLiteral):
        self.emit(BytecodeInstruction.PUSH, node.value)

    def visit_Variable(self, node: Variable):
        self.emit(BytecodeInstruction.LOAD, node.name)

    def visit_BinaryOp(self, node: BinaryOp):
        if node.operator == "and":
            false_label = self.new_label("and_false")
            end_label = self.new_label("and_end")
            self.visit(node.left)
            self.emit(BytecodeInstruction.JUMP_IF_FALSE, false_label)
            self.visit(node.right)
            self.emit(BytecodeInstruction.NOT)
            self.emit(BytecodeInstruction.NOT)
            self.emit(BytecodeInstruction.JUMP, end_label)
            self.emit_label(false_label)
            self.emit(BytecodeInstruction.PUSH, False)
            self.emit_label(end_label)
            return
        if node.operator == "or":
            true_label = self.new_label("or_true")
            end_label = self.new_label("or_end")
            self.visit(node.left)
            self.emit(BytecodeInstruction.JUMP_IF_TRUE, true_label)
            self.visit(node.right)
            self.emit(BytecodeInstruction.NOT)
            self.emit(BytecodeInstruction.NOT)
            self.emit(BytecodeInstruction.JUMP, end_label)
            self.emit_label(true_label)
            self.emit(BytecodeInstruction.PUSH, True)
            self.emit_label(end_label)
            return

        self.visit(node.left)
        self.visit(node.right)
        opcodes = {
            "plus": BytecodeInstruction.ADD,
            "minus": BytecodeInstruction.SUB,
            "times": BytecodeInstruction.MUL,
            "over": BytecodeInstruction.DIV,
            "div": BytecodeInstruction.IDIV,
            "above": BytecodeInstruction.GT,
            "below": BytecodeInstruction.LT,
            "equals": BytecodeInstruction.EQ,
        }
        opcode = opcodes.get(node.operator)
        if opcode is None:
            raise CompilerError(f"Unknown binary operator: {node.operator}")
        self.emit(opcode)

    def visit_UnaryOp(self, node: UnaryOp):
        if node.operator == "-":
            self.emit(BytecodeInstruction.PUSH, 0)
            self.visit(node.operand)
            self.emit(BytecodeInstruction.SUB)
        elif node.operator == "not":
            self.visit(node.operand)
            self.emit(BytecodeInstruction.NOT)
        else:
            raise CompilerError(f"Unknown unary operator: {node.operator}")

    def visit_FunctionCall(self, node: FunctionCall):
        # The VM pops the first argument first, so push arguments right-to-left.
        for argument in reversed(node.arguments):
            self.visit(argument)
        self.emit(BytecodeInstruction.CALL, (node.name, len(node.arguments)))

    def visit_ExpressionStatement(self, node: ExpressionStatement):
        self.visit(node.expression)
        self.emit(BytecodeInstruction.POP)

    def visit_Assignment(self, node: Assignment):
        self.visit(node.value)
        self.emit(BytecodeInstruction.STORE, node.variable)

    def visit_Output(self, node: Output):
        self.visit(node.expression)
        self.emit(BytecodeInstruction.OUTPUT)

    def visit_Input(self, node: Input):
        self.visit(node.prompt)
        self.emit(BytecodeInstruction.INPUT, node.variable)

    def visit_Conditional(self, node: Conditional):
        else_label = self.new_label("else")
        end_label = self.new_label("if_end")
        self.visit(node.condition)
        self.emit(BytecodeInstruction.JUMP_IF_FALSE, else_label if node.else_branch is not None else end_label)
        for statement in node.if_branch:
            self.visit(statement)
        if node.else_branch is not None:
            self.emit(BytecodeInstruction.JUMP, end_label)
            self.emit_label(else_label)
            for statement in node.else_branch:
                self.visit(statement)
        self.emit_label(end_label)

    def visit_RepeatLoop(self, node: RepeatLoop):
        index = self.repeat_counter
        self.repeat_counter += 1
        counter_name = f"__paso_repeat_counter_{index}"
        limit_name = f"__paso_repeat_limit_{index}"

        self.emit(BytecodeInstruction.PUSH, 0)
        self.emit(BytecodeInstruction.STORE, counter_name)
        self.visit(node.count)
        self.emit(BytecodeInstruction.TO_INT)
        self.emit(BytecodeInstruction.STORE, limit_name)

        start_label = self.new_label("repeat_start")
        end_label = self.new_label("repeat_end")
        self.emit_label(start_label)
        self.emit(BytecodeInstruction.LOAD, counter_name)
        self.emit(BytecodeInstruction.LOAD, limit_name)
        self.emit(BytecodeInstruction.LT)
        self.emit(BytecodeInstruction.JUMP_IF_FALSE, end_label)
        for statement in node.body:
            self.visit(statement)
        self.emit(BytecodeInstruction.LOAD, counter_name)
        self.emit(BytecodeInstruction.PUSH, 1)
        self.emit(BytecodeInstruction.ADD)
        self.emit(BytecodeInstruction.STORE, counter_name)
        self.emit(BytecodeInstruction.JUMP, start_label)
        self.emit_label(end_label)

    def visit_WhileLoop(self, node: WhileLoop):
        start_label = self.new_label("while_start")
        end_label = self.new_label("while_end")
        self.emit_label(start_label)
        self.visit(node.condition)
        self.emit(BytecodeInstruction.JUMP_IF_FALSE, end_label)
        for statement in node.body:
            self.visit(statement)
        self.emit(BytecodeInstruction.JUMP, start_label)
        self.emit_label(end_label)

    def visit_FunctionDef(self, node: FunctionDef):
        # Function bodies are emitted in the second compilation pass.
        return None

    def visit_Return(self, node: Return):
        self.visit(node.expression)
        self.emit(BytecodeInstruction.RETURN)


def compile_code(code: str):
    tree = Parser(Lexer(code).tokenize()).parse()
    return Compiler().compile(tree)
