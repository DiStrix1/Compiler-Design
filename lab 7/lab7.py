"""
Lab 7 - Shift Reduce Parsing
Implementation of a Shift-Reduce Parser using a parsing table.
This is a bottom-up parsing technique.
"""

from enum import Enum
from typing import List, Dict, Tuple, Optional


class ActionType(Enum):
    """Action types for the parsing table"""
    SHIFT = "shift"
    REDUCE = "reduce"
    ACCEPT = "accept"
    ERROR = "error"


class ParseTreeNode:
    """Node for parse tree"""
    def __init__(self, symbol: str, children: List['ParseTreeNode'] = None):
        self.symbol = symbol
        self.children = children or []
    
    def __repr__(self):
        if not self.children:
            return self.symbol
        children_str = ", ".join(str(child) for child in self.children)
        return f"{self.symbol}({children_str})"


class ShiftReduceParser:
    """
    Shift-Reduce Parser implementation
    Parses input based on a parsing table
    """
    
    def __init__(self):
        self.parsing_table = {}  # (state, symbol) -> (action, value)
        self.goto_table = {}     # (state, non_terminal) -> state
        self.grammar_rules = {}  # rule_id -> (lhs, rhs)
        self.stack = []
        self.input_buffer = []
        self.actions_log = []
        
    def add_rule(self, rule_id: int, lhs: str, rhs: List[str]):
        """Add a grammar rule"""
        self.grammar_rules[rule_id] = (lhs, rhs)
    
    def set_action(self, state: int, symbol: str, action: ActionType, value: Optional[int] = None):
        """Set parsing action for (state, symbol) pair"""
        self.parsing_table[(state, symbol)] = (action, value)
    
    def set_goto(self, state: int, non_terminal: str, next_state: int):
        """Set GOTO entry"""
        self.goto_table[(state, non_terminal)] = next_state
    
    def parse(self, tokens: List[str]) -> Tuple[bool, Optional[ParseTreeNode], List[str]]:
        """
        Parse input tokens using shift-reduce parsing
        Returns: (success, parse_tree, actions_log)
        """
        self.stack = [0]  # Start with initial state
        self.input_buffer = tokens + ['$']  # Add end marker
        self.actions_log = []
        
        token_index = 0
        
        while True:
            current_state = self.stack[-1]
            current_token = self.input_buffer[token_index]
            
            if (current_state, current_token) not in self.parsing_table:
                self.actions_log.append(f"ERROR at state {current_state}, token '{current_token}'")
                return False, None, self.actions_log
            
            action, value = self.parsing_table[(current_state, current_token)]
            
            if action == ActionType.SHIFT:
                # Shift: push token and next state onto stack
                self.actions_log.append(f"Shift '{current_token}' to state {value}")
                self.stack.append(current_token)
                self.stack.append(value)
                token_index += 1
                
            elif action == ActionType.REDUCE:
                # Reduce: pop symbols from stack, apply rule
                rule_id = value
                lhs, rhs = self.grammar_rules[rule_id]
                
                self.actions_log.append(f"Reduce by rule {rule_id}: {lhs} -> {' '.join(rhs)}")
                
                # Pop 2*len(rhs) items from stack (symbols + states)
                for _ in range(len(rhs)):
                    self.stack.pop()  # Pop state
                    self.stack.pop()  # Pop symbol
                
                # Push lhs and goto state
                state = self.stack[-1]
                next_state = self.goto_table.get((state, lhs))
                if next_state is None:
                    self.actions_log.append(f"ERROR: No GOTO for state {state}, non-terminal '{lhs}'")
                    return False, None, self.actions_log
                
                self.stack.append(lhs)
                self.stack.append(next_state)
                
            elif action == ActionType.ACCEPT:
                self.actions_log.append("ACCEPT")
                return True, ParseTreeNode("S", [ParseTreeNode("input")]), self.actions_log
            
            else:
                self.actions_log.append(f"ERROR: Invalid action at state {current_state}, token '{current_token}'")
                return False, None, self.actions_log


class ShiftReduceParserExample:
    """
    Example: Parser for simple arithmetic expressions
    Grammar:
        E -> E + T | T
        T -> T * F | F
        F -> ( E ) | id
    """
    
    @staticmethod
    def create_example_parser():
        """Create a shift-reduce parser for arithmetic expressions"""
        parser = ShiftReduceParser()
        
        # Define grammar rules
        parser.add_rule(1, 'E', ['E', '+', 'T'])
        parser.add_rule(2, 'E', ['T'])
        parser.add_rule(3, 'T', ['T', '*', 'F'])
        parser.add_rule(4, 'T', ['F'])
        parser.add_rule(5, 'F', ['(', 'E', ')'])
        parser.add_rule(6, 'F', ['id'])
        
        # Define parsing table (simplified example with key states)
        # State 0 (initial)
        parser.set_action(0, 'id', ActionType.SHIFT, 5)
        parser.set_action(0, '(', ActionType.SHIFT, 4)
        parser.set_goto(0, 'E', 1)
        parser.set_goto(0, 'T', 2)
        parser.set_goto(0, 'F', 3)
        
        # State 1
        parser.set_action(1, '+', ActionType.SHIFT, 6)
        parser.set_action(1, '$', ActionType.ACCEPT)
        
        # State 2
        parser.set_action(2, '+', ActionType.REDUCE, 2)
        parser.set_action(2, '*', ActionType.SHIFT, 7)
        parser.set_action(2, '$', ActionType.REDUCE, 2)
        parser.set_action(2, ')', ActionType.REDUCE, 2)
        
        # State 3
        parser.set_action(3, '+', ActionType.REDUCE, 4)
        parser.set_action(3, '*', ActionType.REDUCE, 4)
        parser.set_action(3, '$', ActionType.REDUCE, 4)
        parser.set_action(3, ')', ActionType.REDUCE, 4)
        
        # State 4
        parser.set_action(4, 'id', ActionType.SHIFT, 5)
        parser.set_action(4, '(', ActionType.SHIFT, 4)
        parser.set_goto(4, 'E', 8)
        parser.set_goto(4, 'T', 2)
        parser.set_goto(4, 'F', 3)
        
        # State 5
        parser.set_action(5, '+', ActionType.REDUCE, 6)
        parser.set_action(5, '*', ActionType.REDUCE, 6)
        parser.set_action(5, '$', ActionType.REDUCE, 6)
        parser.set_action(5, ')', ActionType.REDUCE, 6)
        
        # State 6
        parser.set_action(6, 'id', ActionType.SHIFT, 5)
        parser.set_action(6, '(', ActionType.SHIFT, 4)
        parser.set_goto(6, 'T', 9)
        parser.set_goto(6, 'F', 3)
        
        # State 7
        parser.set_action(7, 'id', ActionType.SHIFT, 5)
        parser.set_action(7, '(', ActionType.SHIFT, 4)
        parser.set_goto(7, 'F', 10)
        
        # State 8
        parser.set_action(8, '+', ActionType.SHIFT, 6)
        parser.set_action(8, ')', ActionType.SHIFT, 11)
        
        # State 9
        parser.set_action(9, '+', ActionType.REDUCE, 1)
        parser.set_action(9, '*', ActionType.SHIFT, 7)
        parser.set_action(9, '$', ActionType.REDUCE, 1)
        parser.set_action(9, ')', ActionType.REDUCE, 1)
        
        # State 10
        parser.set_action(10, '+', ActionType.REDUCE, 3)
        parser.set_action(10, '*', ActionType.REDUCE, 3)
        parser.set_action(10, '$', ActionType.REDUCE, 3)
        parser.set_action(10, ')', ActionType.REDUCE, 3)
        
        # State 11
        parser.set_action(11, '+', ActionType.REDUCE, 5)
        parser.set_action(11, '*', ActionType.REDUCE, 5)
        parser.set_action(11, '$', ActionType.REDUCE, 5)
        parser.set_action(11, ')', ActionType.REDUCE, 5)
        
        return parser


def main():
    """Test shift-reduce parser"""
    print("=" * 60)
    print("Lab 7 - Shift Reduce Parsing")
    print("=" * 60)
    
    # Create parser for arithmetic expressions
    parser = ShiftReduceParserExample.create_example_parser()
    
    # Test cases
    test_inputs = [
        ['id'],
        ['id', '+', 'id'],
        ['id', '*', 'id'],
        ['id', '+', 'id', '*', 'id'],
        ['(', 'id', '+', 'id', ')'],
    ]
    
    for test_input in test_inputs:
        print(f"\nParsing: {' '.join(test_input)}")
        print("-" * 50)
        success, tree, actions = parser.parse(test_input)
        
        if success:
            print(f"✓ Parsing successful!")
            print(f"Parse tree: {tree}")
        else:
            print(f"✗ Parsing failed!")
        
        for action in actions:
            print(f"  {action}")


if __name__ == "__main__":
    main()
