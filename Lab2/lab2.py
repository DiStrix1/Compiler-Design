# Lab 2: Regular Expression to NFA using Thompson's Construction
# Supports: |  (union), * (closure), concatenation, ()

EPSILON = 'ε'

class NFA:
    def __init__(self, start, accept, transitions):
        self.start = start
        self.accept = accept
        self.transitions = transitions

state_id = 0

def new_state():
    global state_id
    s = state_id
    state_id += 1
    return s

def add_concat(regex):
    result = ""
    for i in range(len(regex)):
        result += regex[i]
        if regex[i] in ")*abcdefghijklmnopqrstuvwxyz" and i+1 < len(regex):
            if regex[i+1] in "(abcdefghijklmnopqrstuvwxyz":
                result += "."
    return result

def precedence(op):
    if op == '*': return 3
    if op == '.': return 2
    if op == '|': return 1
    return 0

def to_postfix(regex):
    output = []
    stack = []

    for ch in regex:
        if ch.isalnum():
            output.append(ch)
        elif ch == '(':
            stack.append(ch)
        elif ch == ')':
            while stack[-1] != '(':
                output.append(stack.pop())
            stack.pop()
        else:
            while stack and precedence(stack[-1]) >= precedence(ch):
                output.append(stack.pop())
            stack.append(ch)

    while stack:
        output.append(stack.pop())

    return output

def build_nfa(postfix):
    stack = []

    for ch in postfix:
        if ch.isalnum():
            s = new_state()
            e = new_state()
            stack.append(NFA(s, e, [(s, ch, e)]))

        elif ch == '.':  # concatenation
            nfa2 = stack.pop()
            nfa1 = stack.pop()
            transitions = nfa1.transitions + nfa2.transitions
            transitions.append((nfa1.accept, EPSILON, nfa2.start))
            stack.append(NFA(nfa1.start, nfa2.accept, transitions))

        elif ch == '|':  # union
            nfa2 = stack.pop()
            nfa1 = stack.pop()
            s = new_state()
            e = new_state()
            transitions = nfa1.transitions + nfa2.transitions
            transitions += [
                (s, EPSILON, nfa1.start),
                (s, EPSILON, nfa2.start),
                (nfa1.accept, EPSILON, e),
                (nfa2.accept, EPSILON, e)
            ]
            stack.append(NFA(s, e, transitions))

        elif ch == '*':  # closure
            nfa = stack.pop()
            s = new_state()
            e = new_state()
            transitions = nfa.transitions + [
                (s, EPSILON, nfa.start),
                (s, EPSILON, e),
                (nfa.accept, EPSILON, nfa.start),
                (nfa.accept, EPSILON, e)
            ]
            stack.append(NFA(s, e, transitions))

    return stack.pop()

if __name__ == "__main__":
    regex = input("Enter regular expression: ")
    regex = add_concat(regex)
    postfix = to_postfix(regex)
    nfa = build_nfa(postfix)

    print("\nNFA Transitions:")
    for t in nfa.transitions:
        print(f"{t[0]} --{t[1]}--> {t[2]}")
    print("Start State:", nfa.start)
    print("Accept State:", nfa.accept)
