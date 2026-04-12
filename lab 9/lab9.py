"""
Lab 9 - Computation of LR(0) Items
Implementation of LR(0) item computation and canonical collection.

LR(0) Item: A production with a dot (.) indicating position in the RHS
Example: E -> . E + T means we haven't seen anything yet
         E -> E . + T means we've seen E
         E -> E + . T means we've seen E +
         E -> E + T . means we've seen the complete RHS

Canonical Collection: Set of all possible LR(0) items sets reachable from the start item
"""

from typing import Set, Dict, List, Tuple, Optional, FrozenSet
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Item:
    """Represents an LR(0) item: A -> α.β"""
    lhs: str
    rhs: Tuple[str, ...]  # Using tuple for hashability
    dot_position: int
    
    def __repr__(self):
        """Pretty print: A -> α.β"""
        rhs_list = list(self.rhs)
        rhs_list.insert(self.dot_position, '•')
        return f"{self.lhs} -> {' '.join(rhs_list)}"
    
    def __hash__(self):
        return hash((self.lhs, self.rhs, self.dot_position))
    
    def __eq__(self, other):
        if not isinstance(other, Item):
            return False
        return (self.lhs == other.lhs and 
                self.rhs == other.rhs and 
                self.dot_position == other.dot_position)
    
    def get_next_symbol(self) -> Optional[str]:
        """Get symbol after the dot"""
        if self.dot_position < len(self.rhs):
            return self.rhs[self.dot_position]
        return None
    
    def advance_dot(self) -> 'Item':
        """Create new item with dot advanced by one position"""
        if self.dot_position < len(self.rhs):
            return Item(self.lhs, self.rhs, self.dot_position + 1)
        return None
    
    def is_complete(self) -> bool:
        """Check if dot is at end (item is complete)"""
        return self.dot_position == len(self.rhs)


class LRGrammar:
    """Grammar for LR(0) analysis"""
    
    def __init__(self):
        self.rules: Dict[str, List[Tuple[str, ...]]] = {}  # A -> [rhs1, rhs2, ...]
        self.non_terminals: Set[str] = set()
        self.terminals: Set[str] = set()
        self.start_symbol: str = None
        self.augmented_start: str = None
    
    def add_rule(self, lhs: str, rhs: List[str]):
        """Add production rule"""
        if lhs not in self.rules:
            self.rules[lhs] = []
        
        self.rules[lhs].append(tuple(rhs))
        self.non_terminals.add(lhs)
        
        for symbol in rhs:
            if symbol != 'ε' and symbol.islower():
                self.terminals.add(symbol)
        
        if self.start_symbol is None:
            self.start_symbol = lhs
    
    def augment(self):
        """Create augmented grammar with new start symbol"""
        self.augmented_start = self.start_symbol + "'"
        old_start = self.start_symbol
        self.rules[self.augmented_start] = [(old_start,)]
        self.non_terminals.add(self.augmented_start)
    
    def is_terminal(self, symbol: str) -> bool:
        """Check if symbol is terminal"""
        return symbol in self.terminals or symbol == 'ε'
    
    def get_productions(self, symbol: str) -> List[Tuple[str, ...]]:
        """Get all productions for a non-terminal"""
        return self.rules.get(symbol, [])


class LRItemSetCollection:
    """Canonical collection of LR(0) item sets"""
    
    def __init__(self, grammar: LRGrammar):
        self.grammar = grammar
        self.states: Dict[int, FrozenSet[Item]] = {}  # state_id -> set of items
        self.goto_table: Dict[Tuple[int, str], Optional[int]] = {}  # (state, symbol) -> next_state
        self.state_counter = 0
        self.item_set_to_state: Dict[FrozenSet[Item], int] = {}
    
    def closure(self, items: Set[Item]) -> Set[Item]:
        """
        Compute closure of an item set.
        
        Algorithm:
        1. Start with given items
        2. For each item A -> α.Bβ in the set:
           - For each production B -> γ:
             - Add B -> .γ to the set
        3. Repeat until no new items are added
        """
        closure_set = set(items)
        added = True
        
        while added:
            added = False
            new_items = set()
            
            for item in closure_set:
                next_symbol = item.get_next_symbol()
                
                if next_symbol and not self.grammar.is_terminal(next_symbol):
                    # next_symbol is a non-terminal
                    productions = self.grammar.get_productions(next_symbol)
                    
                    for prod in productions:
                        new_item = Item(next_symbol, prod, 0)
                        
                        if new_item not in closure_set:
                            new_items.add(new_item)
                            added = True
            
            closure_set |= new_items
        
        return closure_set
    
    def goto(self, items: Set[Item], symbol: str) -> Set[Item]:
        """
        Compute GOTO(items, symbol).
        
        Algorithm:
        1. For each item A -> α.Xβ in items where X = symbol:
           - Add A -> αX.β to result
        2. Return closure of result
        """
        result = set()
        
        for item in items:
            if item.get_next_symbol() == symbol:
                advanced_item = item.advance_dot()
                if advanced_item:
                    result.add(advanced_item)
        
        return self.closure(result)
    
    def build_canonical_collection(self):
        """
        Build canonical collection of LR(0) item sets.
        
        Algorithm:
        1. Augment grammar with new start symbol S' -> S
        2. Initial state: closure({S' -> .S})
        3. For each state and each symbol:
           - Compute GOTO(state, symbol)
           - If new, add as new state
        4. Repeat until no new states
        """
        
        # Augment grammar
        self.grammar.augment()
        
        # Initial item: S' -> .S
        initial_item = Item(self.grammar.augmented_start, 
                           (self.grammar.start_symbol,), 0)
        initial_set = self.closure({initial_item})
        
        # Create initial state
        state_id = self.state_counter
        self.state_counter += 1
        initial_frozen = frozenset(initial_set)
        self.states[state_id] = initial_frozen
        self.item_set_to_state[initial_frozen] = state_id
        
        # Process states
        unprocessed = [state_id]
        
        while unprocessed:
            current_state = unprocessed.pop(0)
            current_items = self.states[current_state]
            
            # Find all symbols in current state
            symbols = set()
            for item in current_items:
                next_sym = item.get_next_symbol()
                if next_sym:
                    symbols.add(next_sym)
            
            # For each symbol, compute GOTO
            for symbol in symbols:
                goto_set = self.goto(current_items, symbol)
                
                if goto_set:
                    frozen_goto = frozenset(goto_set)
                    
                    if frozen_goto not in self.item_set_to_state:
                        # New state
                        next_state = self.state_counter
                        self.state_counter += 1
                        self.states[next_state] = frozen_goto
                        self.item_set_to_state[frozen_goto] = next_state
                        unprocessed.append(next_state)
                    else:
                        next_state = self.item_set_to_state[frozen_goto]
                    
                    # Add to GOTO table
                    self.goto_table[(current_state, symbol)] = next_state
    
    def print_canonical_collection(self):
        """Print all states and items"""
        print("\n" + "=" * 70)
        print("CANONICAL COLLECTION OF LR(0) ITEM SETS")
        print("=" * 70)
        
        for state_id in sorted(self.states.keys()):
            items = self.states[state_id]
            print(f"\nState {state_id}:")
            print("-" * 70)
            for item in sorted(items, key=lambda x: (x.lhs, x.rhs, x.dot_position)):
                print(f"  {item}")
            
            # Print GOTO entries
            gotos = {sym: next_st for (st, sym), next_st in self.goto_table.items() 
                    if st == state_id}
            if gotos:
                print(f"\n  GOTO entries:")
                for symbol in sorted(gotos.keys()):
                    next_state = gotos[symbol]
                    print(f"    GOTO({state_id}, {symbol}) = {next_state}")
    
    def print_goto_table(self):
        """Print GOTO table"""
        print("\n" + "=" * 70)
        print("GOTO TABLE")
        print("=" * 70)
        
        for (from_state, symbol), to_state in sorted(self.goto_table.items()):
            print(f"  GOTO({from_state}, {symbol}) = {to_state}")


def example_grammar():
    """Example: Simple expression grammar"""
    grammar = LRGrammar()
    grammar.add_rule('E', ['E', '+', 'T'])
    grammar.add_rule('E', ['T'])
    grammar.add_rule('T', ['T', '*', 'F'])
    grammar.add_rule('T', ['F'])
    grammar.add_rule('F', ['(', 'E', ')'])
    grammar.add_rule('F', ['id'])
    return grammar


def main():
    """Test LR(0) item computation"""
    print("=" * 70)
    print("Lab 9 - Computation of LR(0) Items")
    print("=" * 70)
    
    # Create grammar
    grammar = example_grammar()
    
    print("\nOriginal Grammar:")
    print("-" * 70)
    for lhs in sorted(grammar.rules.keys()):
        for idx, rhs in enumerate(grammar.rules[lhs]):
            print(f"  {lhs} -> {' '.join(rhs)}")
    
    # Build canonical collection
    collection = LRItemSetCollection(grammar)
    collection.build_canonical_collection()
    
    # Print results
    collection.print_canonical_collection()
    collection.print_goto_table()
    
    print("\n" + "=" * 70)
    print(f"Total states: {len(collection.states)}")
    print("=" * 70)


if __name__ == "__main__":
    main()
