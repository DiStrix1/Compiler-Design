"""
Lab 14 - Implementation of Global Data Flow Analysis
Reaching Definitions, Live Variable Analysis, and Available Expressions analysis.

Data Flow Analysis: Compute information about the flow of data through a program.
- Reaching Definitions (RD): Which definitions can reach each point?
- Live Variables (LV): Which variables are live (used before redefined)?
- Available Expressions (AE): Which expressions have been computed and not invalidated?
"""

from typing import Dict, Set, List, Tuple
from dataclasses import dataclass, field


@dataclass
class BasicBlock:
    """Basic block: sequence of instructions"""
    id: int
    instructions: List[Tuple] = field(default_factory=list)
    predecessors: Set[int] = field(default_factory=set)
    successors: Set[int] = field(default_factory=set)
    
    def __repr__(self):
        return f"B{self.id}"


@dataclass
class ControlFlowGraph:
    """Control flow graph of a program"""
    blocks: Dict[int, BasicBlock] = field(default_factory=dict)
    entry: int = 0
    block_counter: int = 0
    
    def add_block(self) -> BasicBlock:
        """Add new basic block"""
        block = BasicBlock(id=self.block_counter)
        self.blocks[self.block_counter] = block
        self.block_counter += 1
        return block
    
    def add_edge(self, from_id: int, to_id: int):
        """Add edge between blocks"""
        self.blocks[from_id].successors.add(to_id)
        self.blocks[to_id].predecessors.add(from_id)


class ReachingDefinitions:
    """Compute reaching definitions"""
    
    def __init__(self, cfg: ControlFlowGraph):
        self.cfg = cfg
        self.gen: Dict[int, Set[str]] = {}  # Definitions generated in block
        self.kill: Dict[int, Set[str]] = {}  # Definitions killed in block
        self.in_set: Dict[int, Set[str]] = {}  # Definitions reaching entry
        self.out_set: Dict[int, Set[str]] = {}  # Definitions reaching exit
    
    def compute_gen_kill(self):
        """Compute GEN and KILL sets for each block"""
        all_vars = set()
        
        # Collect all variables
        for block in self.cfg.blocks.values():
            for instr in block.instructions:
                if len(instr) >= 2:
                    all_vars.add(instr[-1])  # Result variable
        
        # Compute GEN and KILL
        for block_id, block in self.cfg.blocks.items():
            gen = set()
            kill = set()
            
            for instr in block.instructions:
                if len(instr) >= 2:
                    var = instr[-1]
                    if var not in gen:
                        gen.add(instr)  # Add definition
                    # Kill all other definitions of this variable
                    for d in all_vars:
                        if d == var:
                            for other in list(gen):
                                if other[-1] == var and other != instr:
                                    gen.discard(other)
            
            self.gen[block_id] = gen
            self.kill[block_id] = {d for d in all_vars if any(def_[-1] == d for def_ in gen)}
        
        # Initialize IN and OUT
        for block_id in self.cfg.blocks:
            self.in_set[block_id] = set()
            self.out_set[block_id] = self.gen[block_id].copy()
    
    def analyze(self):
        """Compute reaching definitions using fixed-point iteration"""
        self.compute_gen_kill()
        
        changed = True
        iterations = 0
        
        while changed and iterations < 100:
            changed = False
            iterations += 1
            
            for block_id, block in self.cfg.blocks.items():
                # IN[B] = union of OUT[P] for all predecessors P
                new_in = set()
                for pred_id in block.predecessors:
                    new_in |= self.out_set.get(pred_id, set())
                
                if new_in != self.in_set[block_id]:
                    self.in_set[block_id] = new_in
                    changed = True
                
                # OUT[B] = GEN[B] ∪ (IN[B] - KILL[B])
                new_out = self.gen[block_id] | (self.in_set[block_id] - self.kill[block_id])
                
                if new_out != self.out_set[block_id]:
                    self.out_set[block_id] = new_out
                    changed = True
        
        return iterations
    
    def print_results(self):
        """Print reaching definitions analysis results"""
        print("\n" + "=" * 70)
        print("REACHING DEFINITIONS ANALYSIS")
        print("=" * 70)
        
        for block_id in sorted(self.cfg.blocks.keys()):
            print(f"\nBlock {self.cfg.blocks[block_id]}:")
            print(f"  GEN[B{block_id}] = {self.gen[block_id]}")
            print(f"  KILL[B{block_id}] = {self.kill[block_id]}")
            print(f"  IN[B{block_id}] = {self.in_set[block_id]}")
            print(f"  OUT[B{block_id}] = {self.out_set[block_id]}")


class LiveVariableAnalysis:
    """Compute live variables"""
    
    def __init__(self, cfg: ControlFlowGraph):
        self.cfg = cfg
        self.use: Dict[int, Set[str]] = {}  # Variables used in block
        self.define: Dict[int, Set[str]] = {}  # Variables defined in block
        self.in_set: Dict[int, Set[str]] = {}  # Live variables at entry
        self.out_set: Dict[int, Set[str]] = {}  # Live variables at exit
    
    def compute_use_define(self):
        """Compute USE and DEFINE sets for each block"""
        for block_id, block in self.cfg.blocks.items():
            use = set()
            define = set()
            
            for instr in block.instructions:
                if len(instr) >= 2:
                    # Operands are used
                    for i in range(len(instr) - 1):
                        if isinstance(instr[i], str) and instr[i] not in define:
                            use.add(instr[i])
                    
                    # Result is defined
                    define.add(instr[-1])
            
            self.use[block_id] = use
            self.define[block_id] = define
        
        # Initialize IN and OUT
        for block_id in self.cfg.blocks:
            self.in_set[block_id] = set()
            self.out_set[block_id] = set()
    
    def analyze(self):
        """Compute live variables using backward analysis"""
        self.compute_use_define()
        
        changed = True
        iterations = 0
        
        while changed and iterations < 100:
            changed = False
            iterations += 1
            
            for block_id, block in self.cfg.blocks.items():
                # OUT[B] = union of IN[S] for all successors S
                new_out = set()
                for succ_id in block.successors:
                    new_out |= self.in_set.get(succ_id, set())
                
                if new_out != self.out_set[block_id]:
                    self.out_set[block_id] = new_out
                    changed = True
                
                # IN[B] = USE[B] ∪ (OUT[B] - DEFINE[B])
                new_in = self.use[block_id] | (self.out_set[block_id] - self.define[block_id])
                
                if new_in != self.in_set[block_id]:
                    self.in_set[block_id] = new_in
                    changed = True
        
        return iterations
    
    def print_results(self):
        """Print live variables analysis results"""
        print("\n" + "=" * 70)
        print("LIVE VARIABLES ANALYSIS")
        print("=" * 70)
        
        for block_id in sorted(self.cfg.blocks.keys()):
            print(f"\nBlock {self.cfg.blocks[block_id]}:")
            print(f"  USE[B{block_id}] = {self.use[block_id]}")
            print(f"  DEFINE[B{block_id}] = {self.define[block_id]}")
            print(f"  IN[B{block_id}] = {self.in_set[block_id]}")
            print(f"  OUT[B{block_id}] = {self.out_set[block_id]}")


class AvailableExpressions:
    """Compute available expressions"""
    
    def __init__(self, cfg: ControlFlowGraph):
        self.cfg = cfg
        self.gen: Dict[int, Set[str]] = {}  # Expressions generated
        self.kill: Dict[int, Set[str]] = {}  # Expressions killed
        self.in_set: Dict[int, Set[str]] = {}  # Available at entry
        self.out_set: Dict[int, Set[str]] = {}  # Available at exit
    
    def compute_gen_kill(self, all_expressions: Set[str]):
        """Compute GEN and KILL sets"""
        for block_id, block in self.cfg.blocks.items():
            gen = set()
            kill = set()
            
            for instr in block.instructions:
                if len(instr) >= 3:
                    # Expression: (op, arg1, arg2)
                    expr = f"{instr[1]} {instr[0]} {instr[2]}"
                    gen.add(expr)
                    
                    # Kill expressions using the result variable
                    for other_expr in all_expressions:
                        if instr[-1] in other_expr and expr != other_expr:
                            kill.add(other_expr)
            
            self.gen[block_id] = gen
            self.kill[block_id] = kill
        
        # Initialize
        for block_id in self.cfg.blocks:
            self.in_set[block_id] = all_expressions.copy()
            self.out_set[block_id] = set()
    
    def analyze(self, all_expressions: Set[str]):
        """Compute available expressions"""
        self.compute_gen_kill(all_expressions)
        
        changed = True
        iterations = 0
        
        while changed and iterations < 100:
            changed = False
            iterations += 1
            
            for block_id, block in self.cfg.blocks.items():
                # IN[B] = intersection of OUT[P] for all predecessors
                if block.predecessors:
                    new_in = all_expressions.copy()
                    for pred_id in block.predecessors:
                        new_in &= self.out_set.get(pred_id, all_expressions)
                else:
                    new_in = set()
                
                if new_in != self.in_set[block_id]:
                    self.in_set[block_id] = new_in
                    changed = True
                
                # OUT[B] = GEN[B] ∪ (IN[B] - KILL[B])
                new_out = self.gen[block_id] | (self.in_set[block_id] - self.kill[block_id])
                
                if new_out != self.out_set[block_id]:
                    self.out_set[block_id] = new_out
                    changed = True
        
        return iterations


def create_example_cfg() -> ControlFlowGraph:
    """Create example CFG"""
    cfg = ControlFlowGraph()
    
    # Block 0: Entry block
    b0 = cfg.add_block()
    b0.instructions = [
        ('=', '5', None, 'a'),  # a = 5
        ('=', '3', None, 'b'),  # b = 3
    ]
    
    # Block 1
    b1 = cfg.add_block()
    b1.instructions = [
        ('+', 'a', 'b', 'c'),  # c = a + b
    ]
    
    # Block 2
    b2 = cfg.add_block()
    b2.instructions = [
        ('*', 'c', '2', 'd'),  # d = c * 2
    ]
    
    # Block 3
    b3 = cfg.add_block()
    b3.instructions = [
        ('=', 'd', None, 'e'),  # e = d
    ]
    
    # Add edges
    cfg.add_edge(0, 1)
    cfg.add_edge(1, 2)
    cfg.add_edge(2, 3)
    
    return cfg


def main():
    """Test global data flow analysis"""
    print("=" * 70)
    print("Lab 14 - Implementation of Global Data Flow Analysis")
    print("=" * 70)
    
    cfg = create_example_cfg()
    
    print("\nControl Flow Graph:")
    print("-" * 70)
    for block_id, block in sorted(cfg.blocks.items()):
        print(f"\nBlock {block_id}:")
        for instr in block.instructions:
            print(f"  {instr}")
        print(f"  Successors: {block.successors}")
        print(f"  Predecessors: {block.predecessors}")
    
    # Reaching Definitions
    rd = ReachingDefinitions(cfg)
    iterations = rd.analyze()
    rd.print_results()
    print(f"\nReached fixed-point in {iterations} iterations")
    
    # Live Variables
    lv = LiveVariableAnalysis(cfg)
    iterations = lv.analyze()
    lv.print_results()
    print(f"\nReached fixed-point in {iterations} iterations")


if __name__ == "__main__":
    main()
