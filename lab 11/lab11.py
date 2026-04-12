"""
Lab 11 - Intermediate Code Generation: Quadruple, Triple, Indirect Triple
Implementation of three intermediate code representations.

Quadruple: (op, arg1, arg2, result)
Triple: (op, arg1, arg2) with implicit indexing
Indirect Triple: Uses index references instead of storing actual triples
"""

from typing import List, Dict, Optional, Tuple
from enum import Enum
from dataclasses import dataclass


class OperatorType(Enum):
    """Operator types"""
    ADD = "+"
    SUB = "-"
    MUL = "*"
    DIV = "/"
    POW = "^"
    NEG = "NEG"
    ASSIGN = "="
    LOAD = "LOAD"
    STORE = "STORE"
    PARAM = "PARAM"
    CALL = "CALL"
    RETURN = "RETURN"
    IF = "IF"
    GOTO = "GOTO"
    LABEL = "LABEL"


@dataclass
class Quadruple:
    """Quadruple: (op, arg1, arg2, result)"""
    op: OperatorType
    arg1: Optional[any] = None
    arg2: Optional[any] = None
    result: Optional[any] = None
    
    def __repr__(self):
        return f"({self.op.value}, {self.arg1}, {self.arg2}, {self.result})"


@dataclass
class Triple:
    """Triple: (op, arg1, arg2) with implicit result index"""
    op: OperatorType
    arg1: Optional[any] = None
    arg2: Optional[any] = None
    
    def __repr__(self):
        return f"({self.op.value}, {self.arg1}, {self.arg2})"


@dataclass
class IndirectTriple:
    """Reference to a triple with an index"""
    index: int
    
    def __repr__(self):
        return f"({self.index})"


class QuadrupleGenerator:
    """Generates quadruple intermediate code"""
    
    def __init__(self):
        self.quads: List[Quadruple] = []
        self.temp_counter = 0
    
    def new_temp(self) -> str:
        """Generate new temporary variable"""
        temp = f"t{self.temp_counter}"
        self.temp_counter += 1
        return temp
    
    def emit(self, op: OperatorType, arg1=None, arg2=None, result=None) -> Quadruple:
        """Emit a quadruple"""
        quad = Quadruple(op, arg1, arg2, result)
        self.quads.append(quad)
        return quad
    
    def emit_binary_op(self, op: OperatorType, left: str, right: str) -> str:
        """Emit binary operation and return result"""
        result = self.new_temp()
        self.emit(op, left, right, result)
        return result
    
    def emit_unary_op(self, op: OperatorType, operand: str) -> str:
        """Emit unary operation and return result"""
        result = self.new_temp()
        self.emit(op, operand, None, result)
        return result
    
    def emit_assignment(self, var: str, value: str):
        """Emit assignment"""
        self.emit(OperatorType.ASSIGN, value, None, var)
    
    def print_quads(self):
        """Print all quadruples"""
        print("\n" + "=" * 70)
        print("QUADRUPLE CODE")
        print("=" * 70)
        for idx, quad in enumerate(self.quads):
            print(f"  {idx}: {quad}")


class TripleGenerator:
    """Generates triple intermediate code"""
    
    def __init__(self):
        self.triples: List[Triple] = []
        self.temp_counter = 0
    
    def new_temp(self) -> str:
        """Generate new temporary variable"""
        temp = f"t{self.temp_counter}"
        self.temp_counter += 1
        return temp
    
    def emit(self, op: OperatorType, arg1=None, arg2=None) -> int:
        """Emit a triple and return its index"""
        triple = Triple(op, arg1, arg2)
        self.triples.append(triple)
        return len(self.triples) - 1
    
    def emit_binary_op(self, op: OperatorType, left_idx: int, right_idx: int) -> int:
        """Emit binary operation and return result index"""
        return self.emit(op, f"({left_idx})", f"({right_idx})")
    
    def emit_unary_op(self, op: OperatorType, operand_idx: int) -> int:
        """Emit unary operation and return result index"""
        return self.emit(op, f"({operand_idx})", None)
    
    def emit_number(self, value: any) -> int:
        """Create reference to constant"""
        idx = self.emit(OperatorType.LOAD, value, None)
        return idx
    
    def print_triples(self):
        """Print all triples"""
        print("\n" + "=" * 70)
        print("TRIPLE CODE")
        print("=" * 70)
        for idx, triple in enumerate(self.triples):
            print(f"  {idx}: {triple}")


class IndirectTripleGenerator:
    """Generates indirect triple intermediate code"""
    
    def __init__(self):
        self.triples: List[Triple] = []
        self.indirect_refs: List[int] = []  # Indirect references
        self.temp_counter = 0
    
    def new_temp(self) -> str:
        """Generate new temporary variable"""
        temp = f"t{self.temp_counter}"
        self.temp_counter += 1
        return temp
    
    def emit(self, op: OperatorType, arg1=None, arg2=None) -> int:
        """Emit a triple and return indirect reference"""
        triple = Triple(op, arg1, arg2)
        triple_idx = len(self.triples)
        self.triples.append(triple)
        
        # Create indirect reference
        indirect_idx = len(self.indirect_refs)
        self.indirect_refs.append(triple_idx)
        
        return indirect_idx
    
    def emit_binary_op(self, op: OperatorType, left_ref: int, right_ref: int) -> int:
        """Emit binary operation using indirect references"""
        left_val = f"({self.indirect_refs[left_ref]})"
        right_val = f"({self.indirect_refs[right_ref]})"
        return self.emit(op, left_val, right_val)
    
    def emit_unary_op(self, op: OperatorType, operand_ref: int) -> int:
        """Emit unary operation using indirect reference"""
        operand_val = f"({self.indirect_refs[operand_ref]})"
        return self.emit(op, operand_val, None)
    
    def emit_number(self, value: any) -> int:
        """Create reference to constant"""
        return self.emit(OperatorType.LOAD, value, None)
    
    def print_indirect_triples(self):
        """Print indirect triples"""
        print("\n" + "=" * 70)
        print("INDIRECT TRIPLE CODE")
        print("=" * 70)
        print("\nIndirect References:")
        for idx, triple_idx in enumerate(self.indirect_refs):
            print(f"  {idx}: -> {triple_idx}")
        
        print("\nTriples:")
        for idx, triple in enumerate(self.triples):
            print(f"  {idx}: {triple}")


class ExpressionCompiler:
    """Compiles arithmetic expressions to intermediate code"""
    
    def __init__(self):
        self.quad_gen = QuadrupleGenerator()
        self.triple_gen = TripleGenerator()
        self.indirect_triple_gen = IndirectTripleGenerator()
    
    def compile_expression_quad(self, expr_str: str):
        """Compile expression to quadruple"""
        # Simple evaluation: 2 + 3 * 4
        # Generated code:
        # t0 = 3 * 4
        # t1 = 2 + t0
        
        if '+' in expr_str:
            left, right = expr_str.split('+')
            left = left.strip()
            right = right.strip()
            
            # Compile multiplication first if present
            if '*' in right:
                l, r = right.split('*')
                temp = self.quad_gen.emit_binary_op(OperatorType.MUL, l.strip(), r.strip())
                result = self.quad_gen.emit_binary_op(OperatorType.ADD, left, temp)
            else:
                result = self.quad_gen.emit_binary_op(OperatorType.ADD, left, right)
        
        elif '*' in expr_str:
            left, right = expr_str.split('*')
            result = self.quad_gen.emit_binary_op(OperatorType.MUL, left.strip(), right.strip())
        else:
            result = expr_str
        
        return result
    
    def compile_expression_triple(self, expr_str: str):
        """Compile expression to triple"""
        if '+' in expr_str:
            left, right = expr_str.split('+')
            left = left.strip()
            right = right.strip()
            
            if '*' in right:
                l, r = right.split('*')
                left_idx = self.triple_gen.emit_number(l.strip())
                right_idx = self.triple_gen.emit_number(r.strip())
                mul_idx = self.triple_gen.emit_binary_op(OperatorType.MUL, left_idx, right_idx)
                
                left_idx = self.triple_gen.emit_number(left)
                result_idx = self.triple_gen.emit_binary_op(OperatorType.ADD, left_idx, mul_idx)
            else:
                left_idx = self.triple_gen.emit_number(left)
                right_idx = self.triple_gen.emit_number(right)
                result_idx = self.triple_gen.emit_binary_op(OperatorType.ADD, left_idx, right_idx)
        
        elif '*' in expr_str:
            left, right = expr_str.split('*')
            left_idx = self.triple_gen.emit_number(left.strip())
            right_idx = self.triple_gen.emit_number(right.strip())
            result_idx = self.triple_gen.emit_binary_op(OperatorType.MUL, left_idx, right_idx)
        else:
            result_idx = self.triple_gen.emit_number(expr_str.strip())
        
        return result_idx
    
    def compile_expression_indirect(self, expr_str: str):
        """Compile expression to indirect triple"""
        if '+' in expr_str:
            left, right = expr_str.split('+')
            left = left.strip()
            right = right.strip()
            
            if '*' in right:
                l, r = right.split('*')
                left_ref = self.indirect_triple_gen.emit_number(l.strip())
                right_ref = self.indirect_triple_gen.emit_number(r.strip())
                mul_ref = self.indirect_triple_gen.emit_binary_op(OperatorType.MUL, left_ref, right_ref)
                
                left_ref = self.indirect_triple_gen.emit_number(left)
                result_ref = self.indirect_triple_gen.emit_binary_op(OperatorType.ADD, left_ref, mul_ref)
            else:
                left_ref = self.indirect_triple_gen.emit_number(left)
                right_ref = self.indirect_triple_gen.emit_number(right)
                result_ref = self.indirect_triple_gen.emit_binary_op(OperatorType.ADD, left_ref, right_ref)
        
        elif '*' in expr_str:
            left, right = expr_str.split('*')
            left_ref = self.indirect_triple_gen.emit_number(left.strip())
            right_ref = self.indirect_triple_gen.emit_number(right.strip())
            result_ref = self.indirect_triple_gen.emit_binary_op(OperatorType.MUL, left_ref, right_ref)
        else:
            result_ref = self.indirect_triple_gen.emit_number(expr_str.strip())
        
        return result_ref


def main():
    """Test intermediate code generation"""
    print("=" * 70)
    print("Lab 11 - Intermediate Code Generation")
    print("=" * 70)
    
    test_expressions = [
        "2 + 3",
        "3 * 4",
        "2 + 3 * 4",
    ]
    
    for expr in test_expressions:
        print(f"\n\n{'#' * 70}")
        print(f"Expression: {expr}")
        print(f"{'#' * 70}")
        
        compiler = ExpressionCompiler()
        
        # Compile to quadruple
        print("\n" + "=" * 70)
        print("QUADRUPLE REPRESENTATION")
        print("=" * 70)
        compiler.compile_expression_quad(expr)
        compiler.quad_gen.print_quads()
        
        # Compile to triple
        compiler = ExpressionCompiler()
        print("\n" + "=" * 70)
        print("TRIPLE REPRESENTATION")
        print("=" * 70)
        compiler.compile_expression_triple(expr)
        compiler.triple_gen.print_triples()
        
        # Compile to indirect triple
        compiler = ExpressionCompiler()
        print("\n" + "=" * 70)
        print("INDIRECT TRIPLE REPRESENTATION")
        print("=" * 70)
        compiler.compile_expression_indirect(expr)
        compiler.indirect_triple_gen.print_indirect_triples()


if __name__ == "__main__":
    main()
