"""PASO recursive-descent parser."""

from typing import List, Optional, Set
from lexer import Lexer, Token, TokenType
from ast_nodes import *


class ParserError(Exception):
    """Raised when a token sequence does not match PASO grammar."""


_BINARY_OPERATOR_NAMES = {
    TokenType.PLUS: "plus",
    TokenType.MINUS: "minus",
    TokenType.TIMES: "times",
    TokenType.OVER: "over",
    TokenType.DIV: "div",
    TokenType.ABOVE: "above",
    TokenType.BELOW: "below",
    TokenType.EQUALS: "equals",
    TokenType.AND: "and",
    TokenType.OR: "or",
}


class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0
        self.current_token = self.tokens[0] if self.tokens else None
        self.block_depth = 0
        self.function_depth = 0

    def error(self, message: str):
        if self.current_token and self.current_token.type != TokenType.EOF:
            token = self.current_token
            raise ParserError(
                f"Parse error at line {token.line}, column {token.column}: {message}"
            )
        raise ParserError(f"Parse error at end of file: {message}")

    def advance(self):
        self.pos += 1
        self.current_token = self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def expect(self, token_type: TokenType) -> Token:
        if self.current_token and self.current_token.type == token_type:
            token = self.current_token
            self.advance()
            return token
        actual = self.current_token.type.value if self.current_token else "EOF"
        self.error(f"Expected {token_type.value}, got {actual}")

    def parse(self) -> Program:
        statements = self.parse_block({TokenType.EOF}, nested=False)
        function_names = [stmt.name for stmt in statements if isinstance(stmt, FunctionDef)]
        duplicates = sorted({name for name in function_names if function_names.count(name) > 1})
        if duplicates:
            self.error(f"Duplicate function definition: {duplicates[0]}")
        reserved = sorted(set(function_names) & {"abs", "len", "max", "min"})
        if reserved:
            self.error(f"Function name {reserved[0]!r} is reserved for a built-in")
        return Program(statements)

    def expect_identifier(self, role: str = "identifier") -> str:
        name = self.expect(TokenType.IDENTIFIER).value
        if name.startswith("__paso_"):
            self.error(f"Names beginning with '__paso_' are reserved for the runtime ({role})")
        return name

    def parse_block(self, stop_types: Set[TokenType], nested: bool = True):
        statements = []
        if nested:
            self.block_depth += 1
        try:
            while self.current_token and self.current_token.type not in stop_types:
                if self.current_token.type == TokenType.EOF:
                    break
                previous_position = self.pos
                statement = self.statement()
                if statement is not None:
                    statements.append(statement)
                if self.pos == previous_position:
                    self.error("Parser made no progress while reading a statement")
        finally:
            if nested:
                self.block_depth -= 1
        return statements

    def statement(self):
        if self.current_token is None or self.current_token.type == TokenType.EOF:
            return None
        kind = self.current_token.type
        if kind == TokenType.SAVE:
            return self.assignment()
        if kind == TokenType.SHOW:
            return self.output()
        if kind == TokenType.ASK:
            return self.input()
        if kind == TokenType.WHEN:
            return self.conditional()
        if kind == TokenType.REPEAT:
            return self.repeat_loop()
        if kind == TokenType.WHILE:
            return self.while_loop()
        if kind == TokenType.FUNC:
            return self.function_def()
        if kind == TokenType.RETURN:
            return self.return_stmt()
        expression = self.expression()
        return ExpressionStatement(expression)

    def assignment(self):
        self.expect(TokenType.SAVE)
        value = self.expression()
        self.expect(TokenType.TO)
        name = self.expect_identifier("variable")
        return Assignment(name, value)

    def output(self):
        self.expect(TokenType.SHOW)
        return Output(self.expression())

    def input(self):
        self.expect(TokenType.ASK)
        prompt = self.expression()
        self.expect(TokenType.TO)
        name = self.expect_identifier("variable")
        return Input(prompt, name)

    def conditional(self):
        self.expect(TokenType.WHEN)
        condition = self.expression()
        self.expect(TokenType.THEN)
        if_branch = self.parse_block({TokenType.ELSE, TokenType.DONE})
        else_branch = None
        if self.current_token and self.current_token.type == TokenType.ELSE:
            self.advance()
            else_branch = self.parse_block({TokenType.DONE})
        self.expect(TokenType.DONE)
        return Conditional(condition, if_branch, else_branch)

    def repeat_loop(self):
        self.expect(TokenType.REPEAT)
        count = self.expression()
        body = self.parse_block({TokenType.AGAIN})
        self.expect(TokenType.AGAIN)
        return RepeatLoop(count, body)

    def while_loop(self):
        self.expect(TokenType.WHILE)
        condition = self.expression()
        self.expect(TokenType.DO)
        body = self.parse_block({TokenType.DONE})
        self.expect(TokenType.DONE)
        return WhileLoop(condition, body)

    def function_def(self):
        if self.block_depth:
            self.error("Function definitions must be at the top level")
        self.expect(TokenType.FUNC)
        name = self.expect_identifier("function")
        self.expect(TokenType.LPAREN)
        parameters = []
        if self.current_token and self.current_token.type != TokenType.RPAREN:
            parameters.append(self.expect_identifier("parameter"))
            while self.current_token and self.current_token.type == TokenType.COMMA:
                self.advance()
                parameters.append(self.expect_identifier("parameter"))
        if len(parameters) != len(set(parameters)):
            self.error(f"Function {name!r} has duplicate parameter names")
        self.expect(TokenType.RPAREN)
        self.function_depth += 1
        try:
            body = self.parse_block({TokenType.END})
            self.expect(TokenType.END)
        finally:
            self.function_depth -= 1
        return FunctionDef(name, parameters, body)

    def return_stmt(self):
        if not self.function_depth:
            self.error("'return' is only valid inside a function")
        self.expect(TokenType.RETURN)
        return Return(self.expression())

    # Expressions: OR -> AND -> comparison -> additive -> multiplicative -> unary -> primary.
    def expression(self):
        return self.logical_or()

    def logical_or(self):
        node = self.logical_and()
        while self.current_token and self.current_token.type == TokenType.OR:
            operator = _BINARY_OPERATOR_NAMES[self.current_token.type]
            self.advance()
            node = BinaryOp(operator, node, self.logical_and())
        return node

    def logical_and(self):
        node = self.comparison()
        while self.current_token and self.current_token.type == TokenType.AND:
            operator = _BINARY_OPERATOR_NAMES[self.current_token.type]
            self.advance()
            node = BinaryOp(operator, node, self.comparison())
        return node

    def comparison(self):
        node = self.additive()
        while self.current_token and self.current_token.type in (
            TokenType.ABOVE, TokenType.BELOW, TokenType.EQUALS
        ):
            operator = _BINARY_OPERATOR_NAMES[self.current_token.type]
            self.advance()
            node = BinaryOp(operator, node, self.additive())
        return node

    def additive(self):
        node = self.multiplicative()
        while self.current_token and self.current_token.type in (TokenType.PLUS, TokenType.MINUS):
            operator = _BINARY_OPERATOR_NAMES[self.current_token.type]
            self.advance()
            node = BinaryOp(operator, node, self.multiplicative())
        return node

    def multiplicative(self):
        node = self.unary()
        while self.current_token and self.current_token.type in (
            TokenType.TIMES, TokenType.OVER, TokenType.DIV
        ):
            operator = _BINARY_OPERATOR_NAMES[self.current_token.type]
            self.advance()
            node = BinaryOp(operator, node, self.unary())
        return node

    def unary(self):
        if self.current_token and self.current_token.type in (TokenType.NOT, TokenType.MINUS):
            token = self.current_token
            self.advance()
            operator = "not" if token.type == TokenType.NOT else "-"
            return UnaryOp(operator, self.unary())
        return self.primary()

    def primary(self):
        if not self.current_token:
            self.error("Unexpected end of input")
        token = self.current_token
        if token.type == TokenType.NUMBER:
            self.advance()
            return NumberLiteral(token.value)
        if token.type == TokenType.STRING:
            self.advance()
            return StringLiteral(token.value)
        if token.type == TokenType.TRUE:
            self.advance()
            return BooleanLiteral(True)
        if token.type == TokenType.FALSE:
            self.advance()
            return BooleanLiteral(False)
        if token.type == TokenType.LPAREN:
            self.advance()
            expression = self.expression()
            self.expect(TokenType.RPAREN)
            return expression
        if token.type == TokenType.IDENTIFIER:
            name = token.value
            if name.startswith("__paso_"):
                self.error("Names beginning with '__paso_' are reserved for the runtime")
            self.advance()
            if self.current_token and self.current_token.type == TokenType.LPAREN:
                return self.function_call(name)
            return Variable(name)
        self.error(f"Unexpected token: {token.type.value}")

    def function_call(self, name: str):
        self.expect(TokenType.LPAREN)
        arguments = []
        if self.current_token and self.current_token.type != TokenType.RPAREN:
            arguments.append(self.expression())
            while self.current_token and self.current_token.type == TokenType.COMMA:
                self.advance()
                arguments.append(self.expression())
        self.expect(TokenType.RPAREN)
        return FunctionCall(name, arguments)


def parse(code: str) -> Program:
    return Parser(Lexer(code).tokenize()).parse()
