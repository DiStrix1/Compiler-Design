# Compiler Design Project

A comprehensive compiler implementation and theory-focused labs demonstrating fundamental compiler construction concepts.

## Project Structure

```
Compiler/
├── CompilerPhases/          # Complete compiler implementation
│   ├── lexer.py             # Lexical analyzer
│   ├── parser.py            # Recursive descent parser
│   ├── ast_nodes.py         # AST node definitions
│   ├── semantic.py          # Semantic analyzer
│   ├── ir.py                # Intermediate representation generator
│   ├── main.py              # Driver program
│   └── parser_grammar       # Grammar specification
│
├── Lab2/                    # RE to NFA (Thompson's Construction)
├── Lab3/                    # NFA to DFA (Subset Construction)
├── Lab4/                    # Left Recursion & Left Factoring
├── Lab5/                    # FIRST and FOLLOW Sets
└── Lab6/                    # LL(1) Predictive Parsing Table
```

## CompilerPhases

A working compiler for a simple language with the following features:

### Language Features
- Variable declarations: `int x = 10;`
- Print statements: `likho(expression);`
- Arithmetic expressions: `+`, `-`, `*`, `/`

### Grammar
```
program     → statement*
statement   → declaration | print_stmt
declaration → 'int' IDENTIFIER '=' expression ';'
print_stmt  → 'likho' '(' expression ')' ';'
expression  → term (('+' | '-') term)*
term        → NUMBER | IDENTIFIER
```

### Compiler Phases
1. **Lexer** - Tokenizes source code using regex-based pattern matching
2. **Parser** - Builds AST using recursive descent parsing
3. **Semantic Analyzer** - Validates variable declarations and usage
4. **IR Generator** - Produces three-address code

### Usage
```bash
cd CompilerPhases
python main.py
```

### Example
```
Input:
int x = 10;
likho(x + 5);

Output:
x = 10
t1 = x + 5
print call t1
```

## Lab Experiments

### Lab 2: Regular Expression to NFA
Converts regular expressions to NFAs using **Thompson's Construction**.

**Supported operators:** `|` (union), `*` (closure), concatenation, `()`

```bash
cd Lab2
python lab2.py
```

### Lab 3: NFA to DFA
Converts NFAs to DFAs using **Subset Construction** algorithm.

**Features:**
- Epsilon closure computation
- Move function implementation
- Automatic alphabet detection

```bash
cd Lab3
python lab3.py
```

### Lab 4: Grammar Transformations
Implements two key grammar transformation techniques:

1. **Left Recursion Elimination**
   - Converts `E → E+T | T` to `E → TE'` and `E' → +TE' | ε`

2. **Left Factoring**
   - Extracts common prefixes from productions

```bash
cd Lab4
python lab4.py
```

### Lab 5: FIRST and FOLLOW Sets
Computes FIRST and FOLLOW sets for context-free grammars.

**Example Grammar:**
```
E  → T E'
E' → + T E' | ε
T  → F T'
T' → * F T' | ε
F  → ( E ) | id
```

```bash
cd Lab5
python lab5.py
```

### Lab 6: LL(1) Parsing Table
Constructs predictive parsing tables for LL(1) grammars.

**Algorithm:**
- For each production `A → α`:
  - Add `A → α` to `M[A, a]` for each terminal `a` in `FIRST(α)`
  - If `ε ∈ FIRST(α)`, add `A → α` to `M[A, b]` for each `b` in `FOLLOW(A)`

```bash
cd Lab6
python lab6.py
```

## Requirements

- Python 3.6+
- No external dependencies

## Running the Project

```bash
# Run the complete compiler
cd CompilerPhases
python main.py

# Run individual labs
python Lab2/lab2.py
python Lab3/lab3.py
python Lab4/lab4.py
python Lab5/lab5.py
python Lab6/lab6.py
```

## Topics Covered

| Lab | Topic | Algorithm/Technique |
|-----|-------|---------------------|
| 2 | RE → NFA | Thompson's Construction |
| 3 | NFA → DFA | Subset Construction |
| 4 | Grammar Transformation | Left Recursion Elimination, Left Factoring |
| 5 | Set Computation | FIRST and FOLLOW Sets |
| 6 | Parsing | LL(1) Predictive Parsing Table |
| - | Full Compiler | Lexing, Parsing, Semantic Analysis, IR Generation |
