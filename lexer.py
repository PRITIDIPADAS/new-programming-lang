"""PASO lexical analyser.

The lexer converts source text into a stream of tokens with source locations.
It has no third-party dependencies.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Any, Optional


class TokenType(Enum):
    NUMBER = "NUMBER"
    STRING = "STRING"
    IDENTIFIER = "IDENTIFIER"

    SAVE = "SAVE"
    TO = "TO"
    SHOW = "SHOW"
    ASK = "ASK"
    WHEN = "WHEN"
    THEN = "THEN"
    ELSE = "ELSE"
    DONE = "DONE"
    REPEAT = "REPEAT"
    AGAIN = "AGAIN"
    WHILE = "WHILE"
    DO = "DO"
    FUNC = "FUNC"
    RETURN = "RETURN"
    END = "END"

    PLUS = "PLUS"
    MINUS = "MINUS"
    TIMES = "TIMES"
    OVER = "OVER"
    DIV = "DIV"
    EQUALS = "EQUALS"
    ABOVE = "ABOVE"
    BELOW = "BELOW"
    AND = "AND"
    OR = "OR"
    NOT = "NOT"

    TRUE = "TRUE"
    FALSE = "FALSE"

    LPAREN = "LPAREN"
    RPAREN = "RPAREN"
    COMMA = "COMMA"
    EOF = "EOF"


KEYWORDS = {
    "save": TokenType.SAVE,
    "to": TokenType.TO,
    "show": TokenType.SHOW,
    "ask": TokenType.ASK,
    "when": TokenType.WHEN,
    "then": TokenType.THEN,
    "else": TokenType.ELSE,
    "done": TokenType.DONE,
    "repeat": TokenType.REPEAT,
    "again": TokenType.AGAIN,
    "while": TokenType.WHILE,
    "do": TokenType.DO,
    "func": TokenType.FUNC,
    "return": TokenType.RETURN,
    "end": TokenType.END,
    "plus": TokenType.PLUS,
    "minus": TokenType.MINUS,
    "times": TokenType.TIMES,
    "over": TokenType.OVER,
    "div": TokenType.DIV,
    "equals": TokenType.EQUALS,
    "above": TokenType.ABOVE,
    "below": TokenType.BELOW,
    "and": TokenType.AND,
    "or": TokenType.OR,
    "not": TokenType.NOT,
    "true": TokenType.TRUE,
    "false": TokenType.FALSE,
}

SYMBOLS = {
    "+": (TokenType.PLUS, "plus"),
    "-": (TokenType.MINUS, "minus"),
    "*": (TokenType.TIMES, "times"),
    "/": (TokenType.OVER, "over"),
    "(": (TokenType.LPAREN, "("),
    ")": (TokenType.RPAREN, ")"),
    ",": (TokenType.COMMA, ","),
}


@dataclass(frozen=True)
class Token:
    type: TokenType
    value: Any
    line: int
    column: int

    def __str__(self) -> str:
        return f"Token({self.type.value}, {self.value!r}, line={self.line}, column={self.column})"


class LexerError(Exception):
    """Raised when source text cannot be tokenized."""


class Lexer:
    def __init__(self, text: str):
        self.text = text
        self.pos = 0
        self.line = 1
        self.column = 1
        self.current_char: Optional[str] = text[0] if text else None

    def advance(self) -> None:
        if self.current_char == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        self.pos += 1
        self.current_char = self.text[self.pos] if self.pos < len(self.text) else None

    def peek_char(self, offset: int = 1) -> Optional[str]:
        index = self.pos + offset
        return self.text[index] if index < len(self.text) else None

    def skip_whitespace(self) -> None:
        while self.current_char is not None and self.current_char.isspace():
            self.advance()

    def skip_line_comment(self) -> None:
        while self.current_char is not None and self.current_char != "\n":
            self.advance()

    def skip_block_comment(self) -> None:
        start_line, start_column = self.line, self.column
        self.advance()
        self.advance()
        while self.current_char is not None:
            if self.current_char == "*" and self.peek_char() == "/":
                self.advance()
                self.advance()
                return
            self.advance()
        raise LexerError(
            f"Unterminated block comment starting at line {start_line}, column {start_column}"
        )

    def read_number(self) -> Any:
        start_line, start_column = self.line, self.column
        chars = []
        while self.current_char is not None and self.current_char.isdigit():
            chars.append(self.current_char)
            self.advance()
        if self.current_char == "." and self.peek_char() is not None and self.peek_char().isdigit():
            chars.append(".")
            self.advance()
            while self.current_char is not None and self.current_char.isdigit():
                chars.append(self.current_char)
                self.advance()
        text = "".join(chars)
        value = float(text) if "." in text else int(text)
        return Token(TokenType.NUMBER, value, start_line, start_column)

    def read_string(self) -> Token:
        quote = self.current_char
        start_line, start_column = self.line, self.column
        self.advance()  # opening quote
        chars = []
        escapes = {"n": "\n", "r": "\r", "t": "\t", "\\": "\\", '"': '"', "'": "'"}
        while self.current_char is not None and self.current_char != quote:
            if self.current_char == "\\":
                self.advance()
                if self.current_char is None:
                    break
                chars.append(escapes.get(self.current_char, self.current_char))
                self.advance()
            else:
                chars.append(self.current_char)
                self.advance()
        if self.current_char != quote:
            raise LexerError(
                f"Unterminated string starting at line {start_line}, column {start_column}"
            )
        self.advance()  # closing quote
        return Token(TokenType.STRING, "".join(chars), start_line, start_column)

    def read_identifier(self) -> Token:
        start_line, start_column = self.line, self.column
        chars = []
        while self.current_char is not None and (
            self.current_char.isalnum() or self.current_char == "_"
        ):
            chars.append(self.current_char)
            self.advance()
        value = "".join(chars)
        token_type = KEYWORDS.get(value.lower(), TokenType.IDENTIFIER)
        return Token(token_type, value.lower() if token_type != TokenType.IDENTIFIER else value,
                     start_line, start_column)

    def get_next_token(self) -> Token:
        while self.current_char is not None:
            if self.current_char.isspace():
                self.skip_whitespace()
                continue
            if self.current_char == "/" and self.peek_char() == "/":
                self.skip_line_comment()
                continue
            if self.current_char == "/" and self.peek_char() == "*":
                self.skip_block_comment()
                continue
            if self.current_char.isdigit():
                return self.read_number()
            if self.current_char in ("'", '"'):
                return self.read_string()
            if self.current_char.isalpha() or self.current_char == "_":
                return self.read_identifier()
            if self.current_char in SYMBOLS:
                token_type, value = SYMBOLS[self.current_char]
                token = Token(token_type, value, self.line, self.column)
                self.advance()
                return token
            raise LexerError(
                f"Unknown character {self.current_char!r} at line {self.line}, column {self.column}"
            )
        return Token(TokenType.EOF, None, self.line, self.column)

    def tokenize(self):
        tokens = []
        while True:
            token = self.get_next_token()
            tokens.append(token)
            if token.type == TokenType.EOF:
                return tokens


def tokenize(code: str):
    return Lexer(code).tokenize()
