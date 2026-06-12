from __future__ import annotations
from enum import Enum, auto
from dataclasses import dataclass


class TokenType(Enum):
    KEYWORD     = auto()
    IDENTIFIER  = auto()
    NUMBER      = auto()
    STRING      = auto()
    OPERATOR    = auto()
    PUNCTUATION = auto()
    UNKNOWN     = auto()

@dataclass
class Token:
    lexeme: str
    type:   TokenType

    def __repr__(self) -> str:
        return f"Token({self.lexeme!r}, {self.type.name})"

KEYWORDS: frozenset[str] = frozenset({
    "int", "float", "double", "char", "bool", "void", "string",
    "if", "else", "while", "for", "do", "switch", "case", "break",
    "continue", "return", "class", "struct", "public", "private",
    "protected", "new", "delete", "true", "false", "nullptr", "const", "static",
})

TWO_CHAR_OPS: frozenset[str] = frozenset({
    "==", "!=", "<=", ">=", "&&", "||",
    "++", "--", "+=", "-=", "*=", "/=",
})

OPERATOR_CHARS: frozenset[str] = frozenset("+-*/=<>!&|%^")
PUNCTUATION_CHARS: frozenset[str] = frozenset("(){}[];,.:?#")


class Lexer:
    """Tokenises a C-style source file."""

    def __init__(self, filename: str) -> None:
        with open(filename, "r", encoding="utf-8") as f:
            self._source: str = f.read()
        self._pos: int = 0


    def _current(self) -> str:
        return self._source[self._pos] if self._pos < len(self._source) else "\0"

    def _peek(self, offset: int = 1) -> str:
        p = self._pos + offset
        return self._source[p] if p < len(self._source) else "\0"

    def _advance(self) -> None:
        if self._pos < len(self._source):
            self._pos += 1

    def _skip_whitespace(self) -> None:
        while self._pos < len(self._source) and self._current().isspace():
            self._advance()


    def _read_number(self) -> Token:
        lexeme = ""
        has_dot = False
        while self._current().isdigit() or (self._current() == "." and not has_dot):
            if self._current() == ".":
                has_dot = True
            lexeme += self._current()
            self._advance()
        return Token(lexeme, TokenType.NUMBER)

    def _read_word(self) -> Token:
        lexeme = ""
        while self._current().isalnum() or self._current() == "_":
            lexeme += self._current()
            self._advance()
        token_type = TokenType.KEYWORD if lexeme in KEYWORDS else TokenType.IDENTIFIER
        return Token(lexeme, token_type)

    def _read_string(self) -> Token:
        lexeme = ""
        quote = self._current() 
        lexeme += self._current()
        self._advance()
        while self._pos < len(self._source) and self._current() != quote:
            if self._current() == "\\":
                lexeme += self._current()
                self._advance()
            lexeme += self._current()
            self._advance()
        if self._current() == quote:
            lexeme += self._current()
            self._advance()
        return Token(lexeme, TokenType.STRING)

    def _read_operator(self) -> Token:
        c  = self._current()
        nx = self._peek()
        self._advance()
        two = c + nx
        if two in TWO_CHAR_OPS:
            self._advance()
            return Token(two, TokenType.OPERATOR)
        return Token(c, TokenType.OPERATOR)

    def _read_punctuation(self) -> Token:
        lexeme = self._current()
        self._advance()
        return Token(lexeme, TokenType.PUNCTUATION)

    def tokenize(self) -> list[Token]:
        tokens: list[Token] = []

        while self._pos < len(self._source):
            self._skip_whitespace()
            if self._pos >= len(self._source):
                break

            c = self._current()

            if c == "/" and self._peek() == "/":
                while self._pos < len(self._source) and self._current() != "\n":
                    self._advance()

            if c == "/" and self._peek() == "*":
                self._advance(); self._advance()
                while self._pos < len(self._source):
                    if self._current() == "*" and self._peek() == "/":
                        self._advance(); self._advance()
                        break
                    self._advance()
                continue

            if c.isdigit():
                tokens.append(self._read_number())
            elif c.isalpha() or c == "_":
                tokens.append(self._read_word())
            elif c in ('"', "'"):
                tokens.append(self._read_string())
            elif c in OPERATOR_CHARS:
                tokens.append(self._read_operator())
            elif c in PUNCTUATION_CHARS:
                tokens.append(self._read_punctuation())
            else:
                tokens.append(Token(c, TokenType.UNKNOWN))
                self._advance()

        return tokens

    @staticmethod
    def print_tokens(tokens: list[Token]) -> None:
        col1, col2 = 25, 20
        header = f"{'LEXEME':<{col1}}{'TOKEN TYPE':<{col2}}"
        print(header)
        print("-" * (col1 + col2))
        for tok in tokens:
            print(f"{tok.lexeme:<{col1}}{tok.type.name:<{col2}}")


def main() -> None:
    filename = input("Enter source file name (.txt): ").strip()
    try:
        lexer  = Lexer(filename)
        tokens = lexer.tokenize()
        print(f"\nTotal tokens found: {len(tokens)}\n")
        Lexer.print_tokens(tokens)
    except FileNotFoundError:
        print(f"Error: Cannot open file: {filename}")
    except Exception as exc:
        print(f"Error: {exc}")


if __name__ == "__main__":
    main()
