"""
Lab 10 - Intermediate Code Generation: Postfix and Prefix
Implementation of generating postfix and prefix intermediate code from expressions.

Postfix (Reverse Polish Notation): operands come before operators (2 3 +)
Prefix (Polish Notation): operators come before operands (+ 2 3)
"""

from typing import List, Optional
from enum import Enum
from dataclasses import dataclass


class TokenType(Enum):
    """Token types for expression parsing"""
    NUMBER = "NUMBER"
    PLUS = "PLUS"
    MINUS = "MINUS"
    MULTIPLY = "MULTIPLY"
    DIVIDE = "DIVIDE"
    POWER = "POWER"
    LPAREN = "LPAREN"
    RPAREN = "RPAREN"
    EOF = "EOF"


@dataclass
class Token:
    """Token representation"""
    type: TokenType
    value: any
    
    def __repr__(self):
        if self.type == TokenType.NUMBER:
            return str(self.value)
        return self.type.value


class Lexer:
    """Tokenizes mathematical expressions"""
    
    def __init__(self, expression: str):
        self.expression = expression
        self.pos = 0
        self.tokens = []
    
    def tokenize(self) -> List[Token]:
        """Convert expression string to tokens"""
        while self.pos < len(self.expression):
            char = self.expression[self.pos]
            
            if char.isspace():
                self.pos += 1
            elif char.isdigit():
                self.tokens.append(self._read_number())
            elif char == '+':
                self.tokens.append(Token(TokenType.PLUS, '+'))
                self.pos += 1
            elif char == '-':
                self.tokens.append(Token(TokenType.MINUS, '-'))
                self.pos += 1
            elif char == '*':
                self.tokens.append(Token(TokenType.MULTIPLY, '*'))
                self.pos += 1
            elif char == '/':
                self.tokens.append(Token(TokenType.DIVIDE, '/'))
                self.pos += 1
            elif char == '^':
                self.tokens.append(Token(TokenType.POWER, '^'))
                self.pos += 1
            elif char == '(':
                self.tokens.append(Token(TokenType.LPAREN, '('))
                self.pos += 1
            elif char == ')':
                self.tokens.append(Token(TokenType.RPAREN, ')'))
                self.pos += 1
            else:
                self.pos += 1
        
        self.tokens.append(Token(TokenType.EOF, None))
        return self.tokens
    
    def _read_number(self) -> Token:
        """Read a number token"""
        start = self.pos
        while self.pos < len(self.expression) and self.expression[self.pos].isdigit():
            self.pos += 1
        number = int(self.expression[start:self.pos])
        return Token(TokenType.NUMBER, number)


@dataclass
class ExprNode:
    """AST node for expressions"""
    type: str  # 'number', 'op'
    value: any = None
    left: 'ExprNode' = None
    right: 'ExprNode' = None
    
    def __repr__(self):
        if self.type == 'number':
            return str(self.value)
        return f"({self.left} {self.value} {self.right})"


class ExpressionParser:
    """Parses expressions using recursive descent"""
    
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0
    
    def parse(self) -> ExprNode:
        """Parse expression"""
        return self.parse_expression()
    
    def parse_expression(self) -> ExprNode:
        """Parse: term ((+ | -) term)*"""
        left = self.parse_term()
        
        while self.current_token().type in [TokenType.PLUS, TokenType.MINUS]:
            op = self.current_token().value
            self.consume()
            right = self.parse_term()
            left = ExprNode('op', op, left, right)
        
        return left
    
    def parse_term(self) -> ExprNode:
        """Parse: power ((* | /) power)*"""
        left = self.parse_power()
        
        while self.current_token().type in [TokenType.MULTIPLY, TokenType.DIVIDE]:
            op = self.current_token().value
            self.consume()
            right = self.parse_power()
            left = ExprNode('op', op, left, right)
        
        return left
    
    def parse_power(self) -> ExprNode:
        """Parse: factor (^ factor)*"""
        left = self.parse_factor()
        
        while self.current_token().type == TokenType.POWER:
            op = self.current_token().value
            self.consume()
            right = self.parse_factor()
            left = ExprNode('op', op, left, right)
        
        return left
    
    def parse_factor(self) -> ExprNode:
        """Parse: number | ( expression )"""
        token = self.current_token()
        
        if token.type == TokenType.NUMBER:
            self.consume()
            return ExprNode('number', token.value)
        
        elif token.type == TokenType.LPAREN:
            self.consume()
            expr = self.parse_expression()
            self.consume()  # consume )
            return expr
        
        elif token.type == TokenType.MINUS:
            # Unary minus
            self.consume()
            operand = self.parse_factor()
            return ExprNode('op', '-', ExprNode('number', 0), operand)
        
        else:
            raise ValueError(f"Unexpected token: {token}")
    
    def current_token(self) -> Token:
        """Get current token"""
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return Token(TokenType.EOF, None)
    
    def consume(self):
        """Move to next token"""
        self.pos += 1


class IntermediateCodeGenerator:
    """Generates postfix and prefix code from AST"""
    
    @staticmethod
    def generate_postfix(ast: ExprNode) -> List[str]:
        """
        Generate postfix (RPN) code.
        Algorithm: In-order traversal, operators go after operands
        """
        if ast.type == 'number':
            return [str(ast.value)]
        
        left_code = IntermediateCodeGenerator.generate_postfix(ast.left)
        right_code = IntermediateCodeGenerator.generate_postfix(ast.right)
        
        return left_code + right_code + [ast.value]
    
    @staticmethod
    def generate_prefix(ast: ExprNode) -> List[str]:
        """
        Generate prefix code.
        Algorithm: Pre-order traversal, operators go before operands
        """
        if ast.type == 'number':
            return [str(ast.value)]
        
        left_code = IntermediateCodeGenerator.generate_prefix(ast.left)
        right_code = IntermediateCodeGenerator.generate_prefix(ast.right)
        
        return [ast.value] + left_code + right_code
    
    @staticmethod
    def generate_infix(ast: ExprNode) -> str:
        """
        Generate infix code with minimal parentheses.
        """
        if ast.type == 'number':
            return str(ast.value)
        
        left_str = IntermediateCodeGenerator.generate_infix(ast.left)
        right_str = IntermediateCodeGenerator.generate_infix(ast.right)
        
        return f"({left_str} {ast.value} {right_str})"
    
    @staticmethod
    def evaluate_postfix(postfix: List[str]) -> float:
        """Evaluate postfix expression"""
        stack = []
        
        for item in postfix:
            if item in ['+', '-', '*', '/', '^']:
                right = stack.pop()
                left = stack.pop()
                
                if item == '+':
                    result = left + right
                elif item == '-':
                    result = left - right
                elif item == '*':
                    result = left * right
                elif item == '/':
                    result = left / right
                elif item == '^':
                    result = left ** right
                
                stack.append(result)
            else:
                stack.append(float(item))
        
        return stack[0]
    
    @staticmethod
    def evaluate_prefix(prefix: List[str]) -> float:
        """Evaluate prefix expression by processing from right to left"""
        stack = []
        
        # Process from right to left
        for item in reversed(prefix):
            if item in ['+', '-', '*', '/', '^']:
                left = stack.pop()
                right = stack.pop()
                
                if item == '+':
                    result = left + right
                elif item == '-':
                    result = left - right
                elif item == '*':
                    result = left * right
                elif item == '/':
                    result = left / right
                elif item == '^':
                    result = left ** right
                
                stack.append(result)
            else:
                stack.append(float(item))
        
        return stack[0]


def main():
    """Test intermediate code generation"""
    print("=" * 70)
    print("Lab 10 - Intermediate Code Generation: Postfix and Prefix")
    print("=" * 70)
    
    test_expressions = [
        "2 + 3",
        "2 + 3 * 4",
        "(2 + 3) * 4",
        "10 - 5 + 2",
        "2 ^ 3 ^ 2",
        "(2 + 3) * (4 - 1)",
        "10 / 2 + 3 * 4",
    ]
    
    for expr_str in test_expressions:
        print(f"\n{'=' * 70}")
        print(f"Expression: {expr_str}")
        print("-" * 70)
        
        try:
            # Tokenize
            lexer = Lexer(expr_str)
            tokens = lexer.tokenize()
            
            # Parse
            parser = ExpressionParser(tokens)
            ast = parser.parse()
            
            # Generate intermediate codes
            postfix = IntermediateCodeGenerator.generate_postfix(ast)
            prefix = IntermediateCodeGenerator.generate_prefix(ast)
            infix = IntermediateCodeGenerator.generate_infix(ast)
            
            print(f"Infix (parsed):  {infix}")
            print(f"Postfix (RPN):   {' '.join(postfix)}")
            print(f"Prefix (PN):     {' '.join(prefix)}")
            
            # Evaluate
            result_postfix = IntermediateCodeGenerator.evaluate_postfix(postfix)
            result_prefix = IntermediateCodeGenerator.evaluate_prefix(prefix)
            
            print(f"Evaluation (postfix): {result_postfix}")
            print(f"Evaluation (prefix):  {result_prefix}")
            
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()
