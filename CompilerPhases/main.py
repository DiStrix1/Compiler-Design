from lexer import Lexer
from parser import Parser
from semantic import SemanticAnalyzer
from ir import IRGenerator

source_code = """
int x = 10;
likho(x + 5);
"""

lexer = Lexer(source_code)
tokens = lexer.tokenize()
print("Output of Lexer:")
print(tokens)
print("=================================================================================================")

parser = Parser(tokens)
ast = parser.parse()
print("Output of Parser:")
print(ast)
print("=================================================================================================")

semantic = SemanticAnalyzer()
semantic.analyze(ast)
print("Output of Semantic Analyzer:")
print("Semantic analysis passed")
print("=================================================================================================")

ir = IRGenerator()
instructions = ir.generate(ast)
print("Output of IR Generator:")
for instr in instructions:
    print(instr)
print("================================================================================================="   )