from ast_nodes import *
class IRInstruction:
    def __init__(self, result, op, arg1=None, arg2=None):
        self.result = result
        self.op = op
        self.arg1 = arg1
        self.arg2 = arg2

    def __repr__(self):
        if self.op == "=":
            return f"{self.result} = {self.arg1}"
        return f"{self.result} = {self.arg1} {self.op} {self.arg2}"
    
class IRGenerator:
    def __init__(self):
        self.instructions = []
        self.temp_count = 0
    def new_temp(self):
        self.temp_count += 1
        return f"t{self.temp_count}"
    def generate(self, node):
        method = f"gen_{type(node).__name__}"
        return getattr(self, method)(node)
    def gen_Program(self, node):
        for stmt in node.statements:
            self.generate(stmt)
        return self.instructions
    def gen_Declaration(self, node):
        value = self.generate(node.value)
        self.instructions.append(IRInstruction(node.name, "=", value))
    def gen_Print(self, node):
        value = self.generate(node.expression)
        self.instructions.append(IRInstruction("print", "call", value))
    def gen_BinaryOp(self, node):
        left = self.generate(node.left)
        right = self.generate(node.right)
        temp = self.new_temp()
        self.instructions.append(IRInstruction(temp, node.operator, left, right))
        return temp
    def gen_Number(self, node):
        return node.value
    def gen_Variable(Self, node):
        return node.name
    