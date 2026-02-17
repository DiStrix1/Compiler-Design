from ast_nodes import ( Program, Declaration, Print, BinaryOp, Number, Variable )
class Parser:
    def __init__(self,tokens):
        self.tokens = tokens
        self.pos = 0

    def current(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def eat(self, token_type):
        token = self.current()
        if token and token[0] == token_type:
            self.pos += 1
            return token
        else:
            raise SyntaxError(f"Expected {token_type}, got {token}")
        
    def parse(self):
        statements = []
        while self.pos < len(self.tokens):
            statements.append(self.statement())
        return Program(statements)
    
    def statement(self):
        token_type, value, line = self.current()
        if token_type == "KEYWORD" and value == "int":
            return self.declaration()
        if token_type == "KEYWORD" and value == "likho":
            return self.print_stmt()
        raise SyntaxError(f"Invalid statement at line {line}")
    
    def declaration(self):
        self.eat("KEYWORD")
        name =  self.eat("IDENTIFIER")[1]
        self.eat("ASSIGN")
        value = self.expression()
        self.eat("SEMICOLON")
        return Declaration(name, value)
    
    def print_stmt(self):
        self.eat("KEYWORD")
        self.eat("LPAREN")
        expr = self.expression()
        self.eat("RPAREN")
        self.eat("SEMICOLON")
        return Print(expr)
    
    def expression(self):
        node = self.term()
        while self.current() and self.current()[0] in ("PLUS" , "MINUS"):
            op = self.eat(self.current()[0])[1]
            right = self.term()
            node = BinaryOp(node, op, right)
        return node
    
    def term(self):
        token_type, value, line = self.current()
        if token_type == "NUMBER":
            self.eat("NUMBER")
            return Number(value)
        if token_type == "IDENTIFIER":
            self.eat("IDENTIFIER")
            return Variable(value)
        raise SyntaxError(f"Unexpected token {self.current()} at line {line}")
        