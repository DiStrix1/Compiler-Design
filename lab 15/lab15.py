"""
Lab 15 - Implementation of Storage Allocation Strategies
Implementation of Stack-based storage allocation with support for variables,
function calls, and recursion.

Storage Allocation Strategies:
1. Static: Fixed at compile time (global variables, constants)
2. Stack: Allocated/deallocated on function calls (local variables)
3. Heap: Dynamic allocation at runtime (dynamic data structures)

This lab implements Stack-based allocation.
"""

from typing import Dict, List, Optional, Tuple
from enum import Enum
from dataclasses import dataclass, field


class StorageClass(Enum):
    """Storage class for variables"""
    STATIC = "static"
    AUTO = "auto"  # Stack allocation
    REGISTER = "register"


@dataclass
class Variable:
    """Variable information"""
    name: str
    type_name: str
    storage_class: StorageClass
    size: int  # Size in bytes
    offset: int = -1  # Offset in memory (for stack variables)
    register: Optional[str] = None  # Register allocation


@dataclass
class StackFrame:
    """Stack frame for a function"""
    function_name: str
    variables: Dict[str, Variable] = field(default_factory=dict)
    return_address_offset: int = 0
    saved_fp_offset: int = 0
    local_offset: int = 0
    param_offset: int = 0
    max_alignement: int = 8
    
    def __repr__(self):
        return f"StackFrame({self.function_name})"


class StackAllocator:
    """Manages stack-based memory allocation"""
    
    def __init__(self):
        self.stack_frames: Dict[str, StackFrame] = {}
        self.current_frame: Optional[StackFrame] = None
        self.call_stack: List[str] = []
        self.static_storage: Dict[str, int] = {}  # Static variables
        self.static_counter = 0x400000  # Base address for static storage
        self.register_pool = ['EAX', 'EBX', 'ECX', 'EDX', 'ESI', 'EDI']
        self.used_registers = set()
    
    def create_frame(self, function_name: str) -> StackFrame:
        """Create new stack frame for function"""
        frame = StackFrame(function_name)
        self.stack_frames[function_name] = frame
        return frame
    
    def enter_frame(self, function_name: str):
        """Enter a function (push new frame)"""
        if function_name not in self.stack_frames:
            self.create_frame(function_name)
        
        self.current_frame = self.stack_frames[function_name]
        self.call_stack.append(function_name)
    
    def leave_frame(self):
        """Leave function (pop frame)"""
        if self.call_stack:
            self.call_stack.pop()
        self.current_frame = self.stack_frames.get(self.call_stack[-1]) if self.call_stack else None
    
    def allocate_local(self, var_name: str, type_name: str, size: int) -> Variable:
        """Allocate local variable on stack"""
        if not self.current_frame:
            raise RuntimeError("No current frame")
        
        # Check if already allocated
        if var_name in self.current_frame.variables:
            return self.current_frame.variables[var_name]
        
        # Align offset
        self.current_frame.local_offset = self._align(self.current_frame.local_offset, size)
        
        # Create variable with offset from stack pointer
        var = Variable(var_name, type_name, StorageClass.AUTO, size)
        var.offset = -self.current_frame.local_offset  # Negative relative to SP
        self.current_frame.variables[var_name] = var
        
        # Update local offset
        self.current_frame.local_offset += size
        
        return var
    
    def allocate_register(self, var_name: str, type_name: str) -> Variable:
        """Allocate variable in register"""
        if not self.register_pool:
            # No free registers, allocate on stack
            return self.allocate_local(var_name, type_name, 8)
        
        register = self.register_pool.pop(0)
        self.used_registers.add(register)
        
        var = Variable(var_name, type_name, StorageClass.REGISTER, 8)
        var.register = register
        
        if self.current_frame:
            self.current_frame.variables[var_name] = var
        
        return var
    
    def allocate_static(self, var_name: str, type_name: str, size: int) -> Variable:
        """Allocate static variable"""
        if var_name in self.static_storage:
            # Already allocated
            address = self.static_storage[var_name]
        else:
            address = self.static_counter
            self.static_storage[var_name] = address
            self.static_counter += size
        
        var = Variable(var_name, type_name, StorageClass.STATIC, size)
        var.offset = address
        
        return var
    
    def get_variable_location(self, var_name: str) -> str:
        """Get memory location of variable"""
        if self.current_frame and var_name in self.current_frame.variables:
            var = self.current_frame.variables[var_name]
            
            if var.storage_class == StorageClass.REGISTER:
                return var.register
            elif var.storage_class == StorageClass.AUTO:
                # Offset relative to frame pointer
                return f"[FP{var.offset:+d}]"
            elif var.storage_class == StorageClass.STATIC:
                return f"0x{var.offset:X}"
        
        # Check static storage
        if var_name in self.static_storage:
            return f"0x{self.static_storage[var_name]:X}"
        
        raise ValueError(f"Variable '{var_name}' not found")
    
    def _align(self, offset: int, size: int, alignment: int = 8) -> int:
        """Align offset to boundary"""
        remainder = offset % alignment
        if remainder != 0:
            return offset + (alignment - remainder)
        return offset
    
    def free_register(self, register: str):
        """Free a register"""
        self.used_registers.discard(register)
        self.register_pool.append(register)
    
    def print_frame_info(self):
        """Print current frame information"""
        if not self.current_frame:
            print("No current frame")
            return
        
        frame = self.current_frame
        print(f"\nStack Frame: {frame.function_name}")
        print("-" * 70)
        
        total_size = frame.local_offset
        print(f"Total local storage: {total_size} bytes")
        
        print(f"\nVariables in {frame.function_name}:")
        for var_name, var in sorted(frame.variables.items()):
            if var.storage_class == StorageClass.REGISTER:
                print(f"  {var_name:20} ({var.type_name}): {var.register}")
            elif var.storage_class == StorageClass.AUTO:
                print(f"  {var_name:20} ({var.type_name}): [FP{var.offset:+d}]")
            elif var.storage_class == StorageClass.STATIC:
                print(f"  {var_name:20} ({var.type_name}): 0x{var.offset:X}")
    
    def print_static_storage(self):
        """Print static storage allocation"""
        print("\nStatic Storage:")
        print("-" * 70)
        for var_name, address in sorted(self.static_storage.items()):
            print(f"  {var_name:20}: 0x{address:X}")
    
    def print_all_frames(self):
        """Print all stack frames"""
        print("\nAll Stack Frames:")
        print("=" * 70)
        
        for func_name in sorted(self.stack_frames.keys()):
            frame = self.stack_frames[func_name]
            print(f"\n{func_name}:")
            print("-" * 70)
            
            print(f"Local storage size: {frame.local_offset} bytes")
            
            for var_name, var in sorted(frame.variables.items()):
                location = self._get_var_location_string(var)
                print(f"  {var_name:20} ({var.type_name:10}): {location}")
    
    def _get_var_location_string(self, var: Variable) -> str:
        """Get string representation of variable location"""
        if var.storage_class == StorageClass.REGISTER:
            return f"Register {var.register}"
        elif var.storage_class == StorageClass.AUTO:
            return f"[FP{var.offset:+d}]"
        elif var.storage_class == StorageClass.STATIC:
            return f"0x{var.offset:X} (static)"
        return "Unknown"


class MemoryLayout:
    """Visualizes memory layout"""
    
    @staticmethod
    def print_stack_layout(allocator: StackAllocator, func_name: str):
        """Print stack frame layout"""
        if func_name not in allocator.stack_frames:
            print(f"Function '{func_name}' not found")
            return
        
        frame = allocator.stack_frames[func_name]
        
        print(f"\nStack Layout for {func_name}:")
        print("=" * 50)
        print("│                              │")
        print("│ Return Address               │ [FP+8]")
        print("├──────────────────────────────┤")
        print("│ Saved Frame Pointer          │ [FP+0]")
        print("├──────────────────────────────┤")
        
        # Print local variables
        offset = 0
        for var_name, var in sorted(frame.variables.items(), 
                                   key=lambda x: x[1].offset if x[1].offset >= 0 else 0):
            if var.storage_class == StorageClass.AUTO and var.offset < 0:
                print(f"│ {var_name:28} │ [FP{var.offset:+d}]")
                offset += var.size
        
        print("├──────────────────────────────┤")
        print("│ (Stack grows downward)       │")
        print("│                              │")


def example_simple_function():
    """Example: Simple function with local variables"""
    allocator = StackAllocator()
    
    print("=" * 70)
    print("Example 1: Simple Function")
    print("=" * 70)
    
    # Enter function
    allocator.enter_frame("main")
    
    # Allocate variables
    allocator.allocate_local("x", "int", 4)
    allocator.allocate_local("y", "int", 4)
    allocator.allocate_local("z", "double", 8)
    
    allocator.print_frame_info()
    MemoryLayout.print_stack_layout(allocator, "main")


def example_nested_calls():
    """Example: Nested function calls"""
    allocator = StackAllocator()
    
    print("\n\n" + "=" * 70)
    print("Example 2: Nested Function Calls")
    print("=" * 70)
    
    # Function main
    allocator.enter_frame("main")
    allocator.allocate_local("a", "int", 4)
    allocator.allocate_local("b", "int", 4)
    print("\nEntering main:")
    allocator.print_frame_info()
    
    # Call helper
    allocator.enter_frame("helper")
    allocator.allocate_local("temp", "double", 8)
    allocator.allocate_register("count", "int")
    print("\nEntering helper:")
    allocator.print_frame_info()
    
    # Return from helper
    allocator.leave_frame()
    print("\nBack in main:")
    allocator.print_frame_info()
    
    # Print all frames
    allocator.print_all_frames()


def example_static_variables():
    """Example: Static variables"""
    allocator = StackAllocator()
    
    print("\n\n" + "=" * 70)
    print("Example 3: Static Variables")
    print("=" * 70)
    
    # Allocate static variables
    allocator.allocate_static("global_counter", "int", 4)
    allocator.allocate_static("pi", "double", 8)
    
    allocator.enter_frame("function1")
    allocator.allocate_local("local_x", "int", 4)
    
    allocator.print_frame_info()
    allocator.print_static_storage()


def main():
    """Test storage allocation"""
    print("=" * 70)
    print("Lab 15 - Implementation of Storage Allocation Strategies")
    print("=" * 70)
    
    example_simple_function()
    example_nested_calls()
    example_static_variables()


if __name__ == "__main__":
    main()
