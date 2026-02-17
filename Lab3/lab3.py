# Lab 3: NFA to DFA using Subset Construction
# Supports ε-transitions

EPSILON = 'ε'

# ---------- NFA DEFINITION ----------
# This NFA corresponds to regex: ab*
# (You can change this NFA if needed)

nfa_transitions = {
    0: {'a': {1}},
    1: {'ε': {4}},
    4: {'ε': {2, 5}},
    2: {'b': {3}},
    3: {'ε': {2, 5}}
}
nfa_start_state = 0
nfa_accept_states = {5}

# ---------- HELPER FUNCTIONS ----------

def epsilon_closure(states):
    stack = list(states)
    closure = set(states)

    while stack:
        state = stack.pop()
        for next_state in nfa_transitions.get(state, {}).get(EPSILON, []):
            if next_state not in closure:
                closure.add(next_state)
                stack.append(next_state)

    return closure

def move(states, symbol):
    result = set()
    for state in states:
        result |= nfa_transitions.get(state, {}).get(symbol, set())
    return result

def get_alphabet():
    symbols = set()
    for trans in nfa_transitions.values():
        for symbol in trans:
            if symbol != EPSILON:
                symbols.add(symbol)
    return symbols

# ---------- SUBSET CONSTRUCTION ----------

def nfa_to_dfa():
    alphabet = get_alphabet()

    start = frozenset(epsilon_closure({nfa_start_state}))
    dfa_states = [start]
    dfa_transitions = {}
    dfa_accept_states = set()

    unmarked = [start]

    while unmarked:
        current = unmarked.pop()

        for symbol in alphabet:
            next_states = epsilon_closure(move(current, symbol))
            if not next_states:
                continue

            next_frozen = frozenset(next_states)
            dfa_transitions[(current, symbol)] = next_frozen

            if next_frozen not in dfa_states:
                dfa_states.append(next_frozen)
                unmarked.append(next_frozen)

    for state in dfa_states:
        if state & nfa_accept_states:
            dfa_accept_states.add(state)

    return dfa_states, dfa_transitions, start, dfa_accept_states

# ---------- MAIN ----------

if __name__ == "__main__":
    dfa_states, dfa_transitions, start_state, accept_states = nfa_to_dfa()

    print("DFA States:")
    for i, state in enumerate(dfa_states):
        print(f"S{i} =", set(state))

    print("\nDFA Start State:")
    print(set(start_state))

    print("\nDFA Accept States:")
    for state in accept_states:
        print(set(state))

    print("\nDFA Transitions:")
    for (state, symbol), next_state in dfa_transitions.items():
        print(f"{set(state)} --{symbol}--> {set(next_state)}")
