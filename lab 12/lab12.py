"""
Lab 12 - A Simple Code Generator
Implementation of a code generator that converts intermediate code to assembly language.
"""

from typing import List, Dict, Optional
from enum import Enum
from dataclasses import dataclass


class Register(Enum):
    """Virtual registers"""
    EAX = "EAX"
    EBX = "EBX"
    ECX = "ECX"
    EDX = "EDX"


@dataclass
class Instruction:
    """Assembly instruction"""
    op: str
    operand1: Optional[str] = None
    operand2: Optional[str] = None
    
    def __repr__(self):
        if self.operand2:
            return f"{self.op} {self.operand1}, {self.operand2}"
        elif self.operand1:
            return f"{self.op} {self.operand1}"
        else:
            return f"{self.op}"


class RegisterAllocator:
    """Manages register allocation"""
    
    def __init__(self):
        self.free_registers = [Register.EAX, Register.EBX, Register.ECX, Register.EDX]
        self.var_to_reg: Dict[str, Register] = {}
        self.reg_to_var: Dict[Register, str] = {}
    
    def allocate(self, var: str) -> Register:
        """Allocate register for variable"""
        if var in self.var_to_reg:
            return self.var_to_reg[var]
        
        if self.free_registers:
            reg = self.free_registers.pop(0)
            self.var_to_reg[var] = reg
            self.reg_to_var[reg] = var
            return reg
        else:
            # Spill: use memory
            return None
    
    def free(self, var: str):
        """Free register for variable"""
        if var in self.var_to_reg:
            reg = self.var_to_reg[var]
            del self.var_to_reg[var]
            del self.reg_to_var[reg]
            self.free_registers.append(reg)
    
    def get_location(self, var: str) -> str:
        """Get location (register or memory) for variable"""
        if var.isdigit():
            return var  # Constant
        
        if var in self.var_to_reg:
            return self.var_to_reg[var].value
        
        # Variable in memory
        return f"[ebp - {len(self.var_to_reg) * 4}]"


class CodeGenerator:
    """Generates assembly code from intermediate code"""
    
    def __init__(self):
        self.code: List[Instruction] = []
        self.allocator = RegisterAllocator()
        self.label_counter = 0
        self.memory_map: Dict[str, int] = {}
        self.memory_offset = 0
    
    def emit(self, op: str, operand1: Optional[str] = None, operand2: Optional[str] = None):
        """Emit assembly instruction"""
        instr = Instruction(op, operand1, operand2)
        self.code.append(instr)
    
    def new_label(self) -> str:
        """Generate new label"""
        label = f"L{self.label_counter}"
        self.label_counter += 1
        return label
    
    def allocate_memory(self, var: str):
        """Allocate memory for variable"""
        if var not in self.memory_map:
            self.memory_map[var] = self.memory_offset
            self.memory_offset += 4
    
    def generate_prologue(self):
        """Generate function prologue"""
        self.emit("PUSH", "EBP")
        self.emit("MOV", "EBP", "ESP")
    
    def generate_epilogue(self):
        """Generate function epilogue"""
        self.emit("MOV", "ESP", "EBP")
        self.emit("POP", "EBP")
        self.emit("RET")
    
    def generate_add(self, left: str, right: str, result: str):
        """Generate addition code"""
        left_loc = self.allocator.get_location(left)
        right_loc = self.allocator.get_location(right)
        result_reg = self.allocator.allocate(result)
        
        self.emit("MOV", result_reg.value, left_loc)
        self.emit("ADD", result_reg.value, right_loc)
    
    def generate_sub(self, left: str, right: str, result: str):
        """Generate subtraction code"""
        left_loc = self.allocator.get_location(left)
        right_loc = self.allocator.get_location(right)
        result_reg = self.allocator.allocate(result)
        
        self.emit("MOV", result_reg.value, left_loc)
        self.emit("SUB", result_reg.value, right_loc)
    
    def generate_mul(self, left: str, right: str, result: str):
        """Generate multiplication code"""
        left_loc = self.allocator.get_location(left)
        right_loc = self.allocator.get_location(right)
        
        self.emit("MOV", "EAX", left_loc)
        self.emit("MOV", "EBX", right_loc)
        self.emit("MUL", "EBX")
        self.emit("MOV", self.allocator.allocate(result).value, "EAX")
    
    def generate_div(self, left: str, right: str, result: str):
        """Generate division code"""
        left_loc = self.allocator.get_location(left)
        right_loc = self.allocator.get_location(right)
        
        self.emit("MOV", "EAX", left_loc)
        self.emit("MOV", "EBX", right_loc)
        self.emit("DIV", "EBX")
        self.emit("MOV", self.allocator.allocate(result).value, "EAX")
    
    def generate_assignment(self, var: str, value: str):
        """Generate assignment code"""
        self.allocate_memory(var)
        value_loc = self.allocator.get_location(value)
        var_loc = self.allocator.allocate(var)
        
        self.emit("MOV", var_loc.value, value_loc)
    
    def generate_store(self, var: str, reg: str):
        """Generate store to memory"""
        var_addr = self.memory_map.get(var, 0)
        self.emit("MOV", f"[ebp - {var_addr}]", reg)
    
    def generate_load(self, reg: str, var: str):
        """Generate load from memory"""
        var_addr = self.memory_map.get(var, 0)
        self.emit("MOV", reg, f"[ebp - {var_addr}]")
    
    def print_code(self):
        """Print generated assembly code"""
        print("\n" + "=" * 70)
        print("GENERATED ASSEMBLY CODE")
        print("=" * 70)
        
        for idx, instr in enumerate(self.code):
            print(f"  {idx:3d}: {instr}")


class IntermediateToAssembly:
    """Converts intermediate code to assembly"""
    
    @staticmethod
    def generate_from_quads(quads: List) -> CodeGenerator:
        """Generate assembly from quadruples"""
        gen = CodeGenerator()
        gen.generate_prologue()
        
        # Simple code generation
        # Assumes quads are tuples: (op, arg1, arg2, result)
        for quad in quads:
            op = quad[0]
            
            if op == '+':
                gen.generate_add(quad[1], quad[2], quad[3])
            elif op == '-':
                gen.generate_sub(quad[1], quad[2], quad[3])
            elif op == '*':
                gen.generate_mul(quad[1], quad[2], quad[3])
            elif op == '/':
                gen.generate_div(quad[1], quad[2], quad[3])
            elif op == '=':
                gen.generate_assignment(quad[3], quad[1])
        
        gen.generate_epilogue()
        return gen


def main():
    """Test code generation"""
    print("=" * 70)
    print("Lab 12 - A Simple Code Generator")
    print("=" * 70)
    
    # Example intermediate code (quadruples)
    # t0 = 3 * 4
    # t1 = 2 + t0
    # result = t1
    
    quads = [
        ('*', '3', '4', 't0'),
        ('+', '2', 't0', 't1'),
        ('=', 't1', None, 'result'),
    ]
    
    print("\nIntermediate Code (Quadruples):")
    print("-" * 70)
    for idx, quad in enumerate(quads):
        print(f"  {idx}: {quad}")
    
    # Generate assembly
    gen = IntermediateToAssembly.generate_from_quads(quads)
    gen.print_code()
    
    # Example 2: Expression compilation
    print("\n\n" + "=" * 70)
    print("EXAMPLE 2: Direct Expression Compilation")
    print("=" * 70)
    
    gen2 = CodeGenerator()
    gen2.generate_prologue()
    
    # Compile: x = (5 + 3) * 2
    print("\nExpression: x = (5 + 3) * 2")
    print("-" * 70)
    
    gen2.emit("MOV", "EAX", "5")
    gen2.emit("ADD", "EAX", "3")
    gen2.emit("MOV", "EBX", "2")
    gen2.emit("MUL", "EBX")
    gen2.emit("MOV", "[ebp - 4]", "EAX")  # Store in x
    
    gen2.generate_epilogue()
    gen2.print_code()


if __name__ == "__main__":
    main()
