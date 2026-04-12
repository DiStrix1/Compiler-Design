# Compiler Design

This repository contains compiler design lab programs and a mini compiler pipeline written in Python.

## Repository Layout

```text
Compiler/
|-- CompilerPhases/         # End-to-end compiler phases
|   |-- lexer.py
|   |-- parser.py
|   |-- ast_nodes.py
|   |-- semantic.py
|   |-- ir.py
|   |-- main.py
|   `-- parser_grammar
|-- Lab2/                   # RE to NFA (Thompson construction)
|-- Lab3/                   # NFA to DFA (Subset construction)
|-- Lab4/                   # Left recursion and left factoring
|-- Lab5/                   # FIRST and FOLLOW
|-- Lab6/                   # LL(1) predictive parsing table
|-- lab 7/                  # Shift-reduce parsing
|-- lab 8/                  # LEADING and TRAILING
|-- lab 9/                  # LR(0) items
|-- lab 10/                 # Intermediate code: postfix, prefix
|-- lab 11/                 # Intermediate code: quadruple, triple, indirect triple
|-- lab 12/                 # Simple code generator
|-- lab 13/                 # DAG implementation
|-- lab 14/                 # Global data flow analysis
`-- lab 15/                 # Storage allocation strategy (stack)
```

## Requirements

- Python 3.8+
- No external dependencies for the lab scripts

## Run Compiler Phases

```bash
python CompilerPhases/main.py
```

## Run Individual Labs

```bash
python Lab2/lab2.py
python Lab3/lab3.py
python Lab4/lab4.py
python Lab5/lab5.py
python Lab6/lab6.py
python "lab 7/lab7.py"
python "lab 8/lab8.py"
python "lab 9/lab9.py"
python "lab 10/lab10.py"
python "lab 11/lab11.py"
python "lab 12/lab12.py"
python "lab 13/lab13.py"
python "lab 14/lab14.py"
python "lab 15/lab15.py"
```

## Labs Covered

- Lab 2: Regular expression to NFA
- Lab 3: NFA to DFA
- Lab 4: Left recursion elimination and left factoring
- Lab 5: FIRST and FOLLOW computation
- Lab 6: LL(1) parsing table construction
- Lab 7: Shift-reduce parsing
- Lab 8: LEADING and TRAILING computation
- Lab 9: LR(0) item construction
- Lab 10: Postfix and prefix generation
- Lab 11: Quadruple, triple, and indirect triple generation
- Lab 12: Simple code generation
- Lab 13: DAG-based optimization
- Lab 14: Global data flow analysis
- Lab 15: Stack-based storage allocation strategy

For implementation details and sample outputs of Labs 7-15, see `LABS_SUMMARY.md`.
