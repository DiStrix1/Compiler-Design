# Lab 4: Elimination of Left Recursion and Left Factoring
# Standalone, theory-focused implementation

def eliminate_left_recursion(non_terminal, productions):
    alpha = []
    beta = []

    for prod in productions:
        if prod.startswith(non_terminal):
            alpha.append(prod[len(non_terminal):])
        else:
            beta.append(prod)

    if not alpha:
        print("No left recursion found.")
        return

    new_nt = non_terminal + "'"

    print(f"\nAfter eliminating left recursion:")
    print(f"{non_terminal} -> ", end="")
    print(" | ".join(b + new_nt for b in beta))

    print(f"{new_nt} -> ", end="")
    print(" | ".join(a + new_nt for a in alpha) + " | ε")


def left_factor(non_terminal, productions):
    prefix = productions[0]
    for prod in productions[1:]:
        i = 0
        while i < min(len(prefix), len(prod)) and prefix[i] == prod[i]:
            i += 1
        prefix = prefix[:i]

    if not prefix:
        print("\nNo left factoring needed.")
        return

    new_nt = non_terminal + "'"

    print(f"\nAfter left factoring:")
    print(f"{non_terminal} -> {prefix}{new_nt}")
    print(f"{new_nt} -> ", end="")
    print(" | ".join(p[len(prefix):] if p[len(prefix):] else "ε" for p in productions))


# ---------------- MAIN ----------------

if __name__ == "__main__":
    print("LAB 4: LEFT RECURSION & LEFT FACTORING\n")

    # -------- LEFT RECURSION EXAMPLE --------
    print("Example 1: Left Recursion")
    non_terminal = "E"
    productions = ["E+T", "T"]

    print("Original Grammar:")
    print("E -> E+T | T")

    eliminate_left_recursion(non_terminal, productions)

    # -------- LEFT FACTORING EXAMPLE --------
    print("\n-----------------------------")
    print("Example 2: Left Factoring")
    non_terminal = "A"
    productions = ["abc", "abd", "aef"]

    print("Original Grammar:")
    print("A -> abc | abd | aef")

    left_factor(non_terminal, productions)
