class ASTNode:
    pass

class Program(ASTNode):
    def __init__(self, statements):
        self.statements = statements
    def __repr__(self):
        return f"Program({self.statements})"
    
class Declaration(ASTNode):
    def __init__(self, name, value):
        self.name = name
        self.value = value
    def __repr__(self):
        return f"Declaration(name={self.name} = {self.value})"

class Print(ASTNode):
    def __init__(self, expression):
        self.expression = expression
    def __repr__(self):
        return f"Print({self.expression})"
    
class BinaryOp(ASTNode):
    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right
    def __repr__(self):
        return f"({self.left} {self.operator} {self.right})"
    
class Number(ASTNode):
    def __init__(self, value):
        self.value = int(value)
    def __repr__(self):
        return str(self.value)
    
class Variable(ASTNode):
    def __init__(self,name):
        self.name = name
    def __repr__(self):
        return self.name