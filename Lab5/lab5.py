# Lab 5: FIRST and FOLLOW sets
# Standalone, theory-focused implementation

grammar = {
    "E": ["T E'"],
    "E'": ["+ T E'", "ε"],
    "T": ["F T'"],
    "T'": ["* F T'", "ε"],
    "F": ["( E )", "id"]
}

FIRST = {}
FOLLOW = {}

def is_terminal(symbol):
    return symbol not in grammar and symbol != "ε"

def compute_first(symbol):
    if symbol in FIRST:
        return FIRST[symbol]

    FIRST[symbol] = set()

    # Terminal
    if is_terminal(symbol):
        FIRST[symbol].add(symbol)
        return FIRST[symbol]

    # Non-terminal
    for production in grammar[symbol]:
        symbols = production.split()

        if symbols[0] == "ε":
            FIRST[symbol].add("ε")
            continue

        for sym in symbols:
            sym_first = compute_first(sym)
            FIRST[symbol].update(sym_first - {"ε"})

            if "ε" not in sym_first:
                break
        else:
            FIRST[symbol].add("ε")

    return FIRST[symbol]

def compute_follow(symbol):
    if symbol in FOLLOW:
        return FOLLOW[symbol]

    FOLLOW[symbol] = set()

    # Start symbol
    if symbol == start_symbol:
        FOLLOW[symbol].add("$")

    for head, productions in grammar.items():
        for prod in productions:
            symbols = prod.split()

            for i in range(len(symbols)):
                if symbols[i] == symbol:
                    if i + 1 < len(symbols):
                        next_sym = symbols[i + 1]
                        FOLLOW[symbol].update(compute_first(next_sym) - {"ε"})
                    else:
                        if head != symbol:
                            FOLLOW[symbol].update(compute_follow(head))

    return FOLLOW[symbol]

# -------- MAIN --------

if __name__ == "__main__":
    start_symbol = list(grammar.keys())[0]

    print("GRAMMAR:")
    for nt, prods in grammar.items():
        print(nt, "->", " | ".join(prods))

    print("\nFIRST sets:")
    for nt in grammar:
        print(f"FIRST({nt}) =", compute_first(nt))

    print("\nFOLLOW sets:")
    for nt in grammar:
        print(f"FOLLOW({nt}) =", compute_follow(nt))
