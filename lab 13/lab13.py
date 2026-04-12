"""
Lab 13 - Implementation of DAG (Directed Acyclic Graph)
DAG is used for common subexpression elimination and code optimization.

A DAG represents expressions as a directed acyclic graph where:
- Internal nodes represent operators
- Leaf nodes represent operands
- Multiple identical subexpressions share the same node
"""

from typing import Dict, List, Set, Optional, Tuple
from dataclasses import dataclass, field


@dataclass
class DAGNode:
    """Node in the DAG"""
    id: int
    op: Optional[str] = None  # Operator, None for leaves
    left: Optional['DAGNode'] = None
    right: Optional['DAGNode'] = None
    value: Optional[any] = None  # For leaf nodes
    identifiers: Set[str] = field(default_factory=set)  # Variables represented by this node
    
    def __repr__(self):
        if self.op is None:
            return f"N{self.id}({self.value})"
        return f"N{self.id}({self.op})"
    
    def is_leaf(self) -> bool:
        """Check if node is a leaf"""
        return self.op is None


class DAGBuilder:
    """Builds a DAG from intermediate code"""
    
    def __init__(self):
        self.nodes: Dict[int, DAGNode] = {}  # id -> node
        self.node_counter = 0
        self.label_to_node: Dict[str, DAGNode] = {}  # variable -> node
        self.expressions: Dict[Tuple, DAGNode] = {}  # (op, left_id, right_id) -> node
    
    def create_leaf(self, value: any) -> DAGNode:
        """Create leaf node for constant/variable"""
        node_id = self.node_counter
        self.node_counter += 1
        
        node = DAGNode(id=node_id, value=value)
        self.nodes[node_id] = node
        
        return node
    
    def create_internal(self, op: str, left: DAGNode, right: Optional[DAGNode] = None) -> DAGNode:
        """Create internal node for operation"""
        # Check if same expression exists
        expr_key = (op, left.id, right.id if right else -1)
        
        if expr_key in self.expressions:
            return self.expressions[expr_key]
        
        # Create new node
        node_id = self.node_counter
        self.node_counter += 1
        
        node = DAGNode(id=node_id, op=op, left=left, right=right)
        self.nodes[node_id] = node
        self.expressions[expr_key] = node
        
        return node
    
    def add_identifier(self, node: DAGNode, var: str):
        """Add identifier to node"""
        node.identifiers.add(var)
        self.label_to_node[var] = node
    
    def build_from_quads(self, quads: List[Tuple]) -> DAGNode:
        """
        Build DAG from quadruple code.
        Quadruples: (op, arg1, arg2, result)
        """
        result_node = None
        
        for quad in quads:
            op, arg1, arg2, result = quad
            
            # Get operands (create leaf nodes if needed)
            if isinstance(arg1, str) and arg1 in self.label_to_node:
                left_node = self.label_to_node[arg1]
            else:
                left_node = self.create_leaf(arg1)
            
            if arg2 is not None:
                if isinstance(arg2, str) and arg2 in self.label_to_node:
                    right_node = self.label_to_node[arg2]
                else:
                    right_node = self.create_leaf(arg2)
            else:
                right_node = None
            
            # Create internal node for operation
            if op in ['+', '-', '*', '/', '^']:
                op_node = self.create_internal(op, left_node, right_node)
            elif op == '=':
                # Assignment: just create mapping
                op_node = left_node
            else:
                # Unary operation
                op_node = self.create_internal(op, left_node)
            
            # Add result identifier
            if result:
                self.add_identifier(op_node, result)
            
            result_node = op_node
        
        return result_node
    
    def get_topological_order(self) -> List[DAGNode]:
        """Get topological ordering of nodes"""
        visited = set()
        order = []
        
        def dfs(node: DAGNode):
            if node.id in visited:
                return
            visited.add(node.id)
            
            if node.left:
                dfs(node.left)
            if node.right:
                dfs(node.right)
            
            order.append(node)
        
        for node_id in sorted(self.nodes.keys()):
            dfs(self.nodes[node_id])
        
        return order
    
    def print_dag(self, root: Optional[DAGNode] = None):
        """Print DAG structure"""
        print("\n" + "=" * 70)
        print("DAG STRUCTURE")
        print("=" * 70)
        
        for node_id in sorted(self.nodes.keys()):
            node = self.nodes[node_id]
            
            if node.is_leaf():
                print(f"  {node} = {node.value}")
            else:
                left_id = node.left.id if node.left else "None"
                right_id = node.right.id if node.right else "None"
                print(f"  {node} = N{left_id} {node.op} N{right_id}")
            
            if node.identifiers:
                print(f"      => {', '.join(sorted(node.identifiers))}")
    
    def eliminate_common_subexpressions(self) -> List[Tuple]:
        """
        Generate optimized code eliminating common subexpressions.
        """
        optimized = []
        node_to_temp: Dict[int, str] = {}  # node_id -> temporary variable
        temp_counter = 0
        
        # Process nodes in topological order
        order = self.get_topological_order()
        
        for node in order:
            if node.is_leaf():
                continue
            
            # Check if this node was already computed (for CSE)
            if node.id in node_to_temp:
                continue
            
            # Generate code for this node
            temp = f"t{temp_counter}"
            temp_counter += 1
            node_to_temp[node.id] = temp
            
            # Get operand temporaries
            left_temp = node_to_temp.get(node.left.id, node.left.value)
            right_temp = node_to_temp.get(node.right.id, node.right.value) if node.right else None
            
            # Emit instruction
            optimized.append((node.op, left_temp, right_temp, temp))
            
            # If this node has identifiers, assign them
            for var in sorted(node.identifiers):
                optimized.append(('=', temp, None, var))
        
        return optimized
    
    def print_optimized_code(self):
        """Print optimized code after CSE"""
        optimized = self.eliminate_common_subexpressions()
        
        print("\n" + "=" * 70)
        print("OPTIMIZED CODE (After Common Subexpression Elimination)")
        print("=" * 70)
        
        for idx, quad in enumerate(optimized):
            op, arg1, arg2, result = quad
            if arg2 is None:
                print(f"  {idx}: {result} = {op} {arg1}")
            else:
                print(f"  {idx}: {result} = {arg1} {op} {arg2}")


def example_cse():
    """Example: Common Subexpression Elimination"""
    # Code with common subexpression:
    # t1 = 2 * 3
    # t2 = 2 * 3  (same as t1)
    # t3 = t1 + t2
    # result = t3
    
    quads = [
        ('*', '2', '3', 't1'),
        ('*', '2', '3', 't2'),
        ('+', 't1', 't2', 't3'),
        ('=', 't3', None, 'result'),
    ]
    
    return quads


def example_complex():
    """Example: Complex expression"""
    # Code: a = b + c
    #       d = b + c
    #       e = a * d
    
    quads = [
        ('+', 'b', 'c', 'a'),
        ('+', 'b', 'c', 'd'),
        ('*', 'a', 'd', 'e'),
    ]
    
    return quads


def main():
    """Test DAG implementation"""
    print("=" * 70)
    print("Lab 13 - Implementation of DAG")
    print("=" * 70)
    
    # Example 1: Common Subexpression Elimination
    print("\n" + "=" * 70)
    print("EXAMPLE 1: Common Subexpression Elimination")
    print("=" * 70)
    
    quads1 = example_cse()
    
    print("\nOriginal Code (Quadruples):")
    print("-" * 70)
    for idx, quad in enumerate(quads1):
        op, arg1, arg2, result = quad
        if arg2 is None:
            print(f"  {idx}: {result} = {op} {arg1}")
        else:
            print(f"  {idx}: {result} = {arg1} {op} {arg2}")
    
    builder1 = DAGBuilder()
    root1 = builder1.build_from_quads(quads1)
    builder1.print_dag(root1)
    builder1.print_optimized_code()
    
    # Example 2: Complex expression with multiple CSE opportunities
    print("\n\n" + "=" * 70)
    print("EXAMPLE 2: Complex Expression with CSE")
    print("=" * 70)
    
    quads2 = example_complex()
    
    print("\nOriginal Code (Quadruples):")
    print("-" * 70)
    for idx, quad in enumerate(quads2):
        op, arg1, arg2, result = quad
        if arg2 is None:
            print(f"  {idx}: {result} = {op} {arg1}")
        else:
            print(f"  {idx}: {result} = {arg1} {op} {arg2}")
    
    builder2 = DAGBuilder()
    root2 = builder2.build_from_quads(quads2)
    builder2.print_dag(root2)
    builder2.print_optimized_code()


if __name__ == "__main__":
    main()
