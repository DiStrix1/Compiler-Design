from ast_nodes import(Program, Declaration, Print, BinaryOp, Number, Variable)

class SemanticAnalyzer:
    def __init__(self):
        self.symbol_table = {}
    def analyze(self, node):
        method_name = f"visit_{type(node).__name__}"
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)
    def generic_visit(self,node):
        raise Exception(f"No visit method for {type(node).__name__}") 
    def visit_Program(self, node):
        for statement in node.statements:
            self.analyze(statement)
    def visit_Declaration(self, node):
        if node.name in self.symbol_table:
            raise Exception(f"Semantic Error: Variable '{node.name}' already declared.")
        self.symbol_table[node.name] = { "type" : "int" }
        self.analyze(node.value)
    def visit_Variable(self, node):
        if node.name not in self.symbol_table:
            raise Exception (f"Semantic Error: Variable '{node.name}' used before declaration.")
    def visit_BinaryOp(self, node):
        self.analyze(node.left)
        self.analyze(node.right)
    def visit_Print(self, node):
        self.analyze(node.expression)
    def visit_Number(self, node):
        pass
