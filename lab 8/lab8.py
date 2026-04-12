"""
Lab 8 - Computation of LEADING AND TRAILING sets
Implementation of LEADING and TRAILING set computation for grammar symbols.
These sets are used in parsing table construction.

LEADING(X): Set of terminals that can appear first in strings derivable from X
TRAILING(X): Set of terminals that can follow X in any sentential form
"""

from typing import Set, Dict, List, Tuple


class GrammarRule:
    """Represents a grammar rule: A -> X1 X2 ... Xn"""
    
    def __init__(self, lhs: str, rhs: List[str]):
        self.lhs = lhs  # Left-hand side (non-terminal)
        self.rhs = rhs  # Right-hand side (list of symbols)
    
    def __repr__(self):
        return f"{self.lhs} -> {' '.join(self.rhs)}"


class Grammar:
    """Represents a context-free grammar"""
    
    def __init__(self):
        self.rules: List[GrammarRule] = []
        self.non_terminals: Set[str] = set()
        self.terminals: Set[str] = set()
        self.start_symbol: str = None
    
    def add_rule(self, lhs: str, rhs: List[str]):
        """Add a production rule"""
        self.rules.append(GrammarRule(lhs, rhs))
        self.non_terminals.add(lhs)
        
        for symbol in rhs:
            if not symbol.isupper() or symbol == 'ε':
                # Assume lowercase letters and special symbols are terminals
                if symbol != 'ε':
                    self.terminals.add(symbol)
            else:
                # Uppercase symbols are non-terminals
                self.non_terminals.add(symbol)
        
        if self.start_symbol is None:
            self.start_symbol = lhs
    
    def is_terminal(self, symbol: str) -> bool:
        """Check if symbol is a terminal"""
        return symbol in self.terminals or symbol == '$'
    
    def is_non_terminal(self, symbol: str) -> bool:
        """Check if symbol is a non-terminal"""
        return symbol in self.non_terminals
    
    def get_rules_for(self, non_terminal: str) -> List[GrammarRule]:
        """Get all rules with given LHS"""
        return [rule for rule in self.rules if rule.lhs == non_terminal]


class LeadingTrailingComputer:
    """
    Computes LEADING and TRAILING sets for grammar symbols
    """
    
    def __init__(self, grammar: Grammar):
        self.grammar = grammar
        self.leading: Dict[str, Set[str]] = {}  # LEADING[X] = set of terminals
        self.trailing: Dict[str, Set[str]] = {}  # TRAILING[X] = set of terminals
        self.null_able: Dict[str, bool] = {}  # Can X derive ε?
    
    def compute_leading(self) -> Dict[str, Set[str]]:
        """
        Compute LEADING sets for all symbols.
        
        Algorithm:
        1. For each terminal a, LEADING(a) = {a}
        2. For each non-terminal A, initialize LEADING(A) = {}
        3. Repeat until no changes:
           For each rule A -> X1 X2 ... Xn:
               For i = 1 to n:
                   LEADING(A) ∪= LEADING(Xi)
                   If Xi cannot derive ε, break
        """
        
        # Initialize
        for terminal in self.grammar.terminals:
            self.leading[terminal] = {terminal}
        
        for non_terminal in self.grammar.non_terminals:
            self.leading[non_terminal] = set()
        
        # Compute LEADING sets
        changed = True
        while changed:
            changed = False
            
            for rule in self.grammar.rules:
                lhs = rule.lhs
                
                for symbol in rule.rhs:
                    if symbol == 'ε':
                        continue
                    
                    before = len(self.leading[lhs])
                    self.leading[lhs] |= self.leading.get(symbol, set())
                    
                    if len(self.leading[lhs]) > before:
                        changed = True
                    
                    # If symbol cannot derive ε, stop
                    if not self._can_derive_epsilon(symbol):
                        break
        
        return self.leading
    
    def compute_nullable(self) -> Dict[str, bool]:
        """
        Compute which non-terminals can derive ε (empty string).
        
        Algorithm:
        1. If A -> ε is a rule, then A is nullable
        2. Repeat until no changes:
           If A -> X1 X2 ... Xn where all Xi are nullable, then A is nullable
        """
        
        # Initialize
        for non_terminal in self.grammar.non_terminals:
            self.null_able[non_terminal] = False
        
        # Mark nullable
        changed = True
        while changed:
            changed = False
            
            for rule in self.grammar.rules:
                if self.null_able[rule.lhs]:
                    continue
                
                # Check if RHS can derive empty
                if len(rule.rhs) == 1 and rule.rhs[0] == 'ε':
                    self.null_able[rule.lhs] = True
                    changed = True
                else:
                    # All symbols must be nullable
                    if all(self.null_able.get(symbol, False) for symbol in rule.rhs 
                           if symbol != 'ε'):
                        self.null_able[rule.lhs] = True
                        changed = True
        
        return self.null_able
    
    def _can_derive_epsilon(self, symbol: str) -> bool:
        """Check if a symbol can derive epsilon"""
        if self.grammar.is_terminal(symbol):
            return False
        return self.null_able.get(symbol, False)
    
    def compute_trailing(self) -> Dict[str, Set[str]]:
        """
        Compute TRAILING sets for all non-terminals.
        
        Algorithm:
        1. TRAILING(S) = {$} where S is start symbol
        2. Repeat until no changes:
           For each rule A -> X1 X2 ... Xn:
               TRAILING(Xn) contains all terminals in TRAILING(A)
               For i = 1 to n-1:
                   TRAILING(Xi) contains all terminals in LEADING(Xi+1)
                   If Xi+1 can derive ε, add TRAILING(Xi+1) to TRAILING(Xi)
        """
        
        # First compute nullable
        self.compute_nullable()
        
        # Initialize
        for non_terminal in self.grammar.non_terminals:
            self.trailing[non_terminal] = set()
        
        # Add end marker to start symbol
        self.trailing[self.grammar.start_symbol].add('$')
        
        # Compute TRAILING sets
        changed = True
        while changed:
            changed = False
            
            for rule in self.grammar.rules:
                lhs = rule.lhs
                
                # Process from right to left
                for i in range(len(rule.rhs) - 1, -1, -1):
                    symbol = rule.rhs[i]
                    
                    if not self.grammar.is_non_terminal(symbol):
                        continue
                    
                    before_len = len(self.trailing.get(symbol, set()))
                    
                    if symbol not in self.trailing:
                        self.trailing[symbol] = set()
                    
                    # Add TRAILING(lhs) to TRAILING(symbol)
                    self.trailing[symbol] |= self.trailing[lhs]
                    
                    # Add terminals that can follow
                    if i < len(rule.rhs) - 1:
                        next_symbol = rule.rhs[i + 1]
                        
                        if self.grammar.is_terminal(next_symbol):
                            self.trailing[symbol].add(next_symbol)
                        else:
                            # Add LEADING of next symbol
                            self.trailing[symbol] |= self.leading.get(next_symbol, set())
                            
                            # If next can derive ε, add terminals after it
                            if self._can_derive_epsilon(next_symbol) and i + 1 < len(rule.rhs) - 1:
                                next_next = rule.rhs[i + 2]
                                if self.grammar.is_terminal(next_next):
                                    self.trailing[symbol].add(next_next)
                    
                    if len(self.trailing.get(symbol, set())) > before_len:
                        changed = True
        
        return self.trailing
    
    def print_sets(self):
        """Print LEADING and TRAILING sets"""
        print("\n" + "=" * 60)
        print("LEADING SETS")
        print("=" * 60)
        for symbol in sorted(self.leading.keys()):
            if not self.grammar.is_terminal(symbol):
                print(f"LEADING({symbol}) = {self.leading[symbol]}")
        
        print("\n" + "=" * 60)
        print("TRAILING SETS")
        print("=" * 60)
        for symbol in sorted(self.trailing.keys()):
            if self.grammar.is_non_terminal(symbol):
                print(f"TRAILING({symbol}) = {self.trailing[symbol]}")
        
        print("\n" + "=" * 60)
        print("NULLABLE SYMBOLS")
        print("=" * 60)
        for symbol in sorted(self.null_able.keys()):
            if self.null_able[symbol]:
                print(f"{symbol} can derive ε")


def example_grammar_1():
    """Example: Simple expression grammar"""
    grammar = Grammar()
    grammar.add_rule('E', ['E', '+', 'T'])
    grammar.add_rule('E', ['T'])
    grammar.add_rule('T', ['T', '*', 'F'])
    grammar.add_rule('T', ['F'])
    grammar.add_rule('F', ['(', 'E', ')'])
    grammar.add_rule('F', ['id'])
    return grammar


def example_grammar_2():
    """Example: Grammar with nullable productions"""
    grammar = Grammar()
    grammar.add_rule('S', ['A', 'B', 'C'])
    grammar.add_rule('A', ['a', 'A'])
    grammar.add_rule('A', ['ε'])
    grammar.add_rule('B', ['b', 'B'])
    grammar.add_rule('B', ['ε'])
    grammar.add_rule('C', ['c'])
    return grammar


def main():
    """Test LEADING and TRAILING computation"""
    print("=" * 60)
    print("Lab 8 - Computation of LEADING AND TRAILING")
    print("=" * 60)
    
    # Example 1: Expression grammar
    print("\n\nEXAMPLE 1: Expression Grammar")
    print("-" * 60)
    grammar1 = example_grammar_1()
    
    print("Grammar Rules:")
    for rule in grammar1.rules:
        print(f"  {rule}")
    
    computer1 = LeadingTrailingComputer(grammar1)
    computer1.compute_leading()
    computer1.compute_trailing()
    computer1.print_sets()
    
    # Example 2: Grammar with nullable productions
    print("\n\nEXAMPLE 2: Grammar with Nullable Productions")
    print("-" * 60)
    grammar2 = example_grammar_2()
    
    print("Grammar Rules:")
    for rule in grammar2.rules:
        print(f"  {rule}")
    
    computer2 = LeadingTrailingComputer(grammar2)
    computer2.compute_leading()
    computer2.compute_trailing()
    computer2.print_sets()


if __name__ == "__main__":
    main()
