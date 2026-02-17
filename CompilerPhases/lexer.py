import re
from typing import List, Tuple
Token = Tuple[str, str, int]
TOKEN_SPECIFICATION = [
    ("EQUAL",       r"=="),
    ("NOT_EQUAL",   r"!="),
    ("ASSIGN",      r"="),
    ("NUMBER",      r"\d+"),
    ("IDENTIFIER",  r"[a-zA-Z_][a-zA-Z0-9_]*"),
    ("PLUS",        r"\+"),
    ("MINUS",       r"-"),
    ("MULTIPLY",    r"\*"),
    ("DIVIDE",      r"/"),
    ("SEMICOLON",   r";"),
    ("LPAREN",      r"\("),
    ("RPAREN",      r"\)"),
    ("SKIP",        r"[ \t\n]+"),
    ("MISMATCH",    r"."),
]
KEYWORDS = {"int" , "likho"}
class Lexer:
    def __init__(self, code:str):
        self.code = code
        self.tokens: List[Token] = []
        self.line = 1
    def tokenize(self) -> List[Token]:
        regex = "|".join(
            f"(?P<{name}>{pattern})"
            for name, pattern in TOKEN_SPECIFICATION
        )
        for match in re.finditer(regex, self.code):
            kind = match.lastgroup
            value = match.group()
            if kind == "SKIP":
                self.line += value.count("\n")
                continue
            if kind == "NUMBER":
                self.tokens.append(("NUMBER", value, self.line))
            elif kind == "IDENTIFIER":
                if value in KEYWORDS:
                    self.tokens.append(("KEYWORD", value, self.line))
                else:
                    self.tokens.append(("IDENTIFIER",value, self.line))
            elif kind == "MISMATCH":
                raise RuntimeError(f"Illegal character {value} at line {self.line}")
            else:
                self.tokens.append((kind, value, self.line))
        return self.tokens