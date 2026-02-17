# Lab 6: Construction of Predictive Parsing Table (LL(1))
# Standalone, theory-focused implementation

grammar = {
    "E": ["T E'"],
    "E'": ["+ T E'", "ε"],
    "T": ["F T'"],
    "T'": ["* F T'", "ε"],
    "F": ["( E )", "id"]
}

FIRST = {
    "E": {"(", "id"},
    "E'": {"+", "ε"},
    "T": {"(", "id"},
    "T'": {"*", "ε"},
    "F": {"(", "id"}
}

FOLLOW = {
    "E": {")", "$"},
    "E'": {")", "$"},
    "T": {"+", ")", "$"},
    "T'": {"+", ")", "$"},
    "F": {"*", "+", ")", "$"}
}

def construct_ll1_table(grammar, FIRST, FOLLOW):
    table = {}

    for non_terminal in grammar:
        for production in grammar[non_terminal]:
            symbols = production.split()
            first_symbol = symbols[0]

            # Case 1: Production starts with terminal
            if first_symbol not in grammar and first_symbol != "ε":
                table[(non_terminal, first_symbol)] = production

            # Case 2: Production starts with non-terminal
            elif first_symbol in grammar:
                for terminal in FIRST[first_symbol]:
                    if terminal != "ε":
                        table[(non_terminal, terminal)] = production

            # Case 3: ε-production
            if first_symbol == "ε" or (
                first_symbol in grammar and "ε" in FIRST[first_symbol]
            ):
                for terminal in FOLLOW[non_terminal]:
                    table[(non_terminal, terminal)] = "ε"

    return table

# ---------------- MAIN ----------------

if __name__ == "__main__":
    print("GRAMMAR:")
    for nt, prods in grammar.items():
        print(nt, "->", " | ".join(prods))

    table = construct_ll1_table(grammar, FIRST, FOLLOW)

    print("\nPREDICTIVE PARSING TABLE (LL(1)):\n")
    for key in sorted(table):
        print(f"M[{key[0]}, {key[1]}] = {key[0]} → {table[key]}")
