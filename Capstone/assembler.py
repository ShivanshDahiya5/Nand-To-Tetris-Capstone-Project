#!/usr/bin/env python3
"""Hack assembler (Nand to Tetris, Project 6) -- Capstone, K = 45.

Usage:  python assembler.py Prog.asm      ->  writes Prog.hack and symbols.txt

Extra feature (K mod 3 == 0): symbols.txt lists every label and every
variable together with its address.

Two readings of the file:
  Pass 1: remove comments / blank lines, record where each (LABEL) points.
  Pass 2: translate each line into 16 bits; new variables get RAM 16, 17, ...
"""
import os
import sys

# ---------- lookup tables ----------
_COMP_A0 = {
    "0": "101010", "1": "111111", "-1": "111010",
    "D": "001100", "A": "110000", "!D": "001101", "!A": "110001",
    "-D": "001111", "-A": "110011", "D+1": "011111", "A+1": "110111",
    "D-1": "001110", "A-1": "110010", "D+A": "000010", "A+D": "000010",
    "D-A": "010011", "A-D": "000111", "D&A": "000000", "A&D": "000000",
    "D|A": "010101", "A|D": "010101",
}
COMP = {}
for _k, _v in _COMP_A0.items():
    COMP[_k] = "0" + _v                      # a-bit = 0 : uses A
    if "A" in _k:
        COMP[_k.replace("A", "M")] = "1" + _v  # a-bit = 1 : uses M

JUMP = {"": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
        "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"}

PREDEFINED = {"SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
              "SCREEN": 16384, "KBD": 24576}
PREDEFINED.update({"R%d" % i: i for i in range(16)})


class AsmError(Exception):
    pass


def clean(raw):
    """Remove comment and all whitespace from one line."""
    return "".join(raw.split("//")[0].split())


def dest_bits(d):
    if any(ch not in "AMD" for ch in d) or len(set(d)) != len(d):
        raise AsmError("invalid destination '%s'" % d)
    return ("1" if "A" in d else "0") + ("1" if "D" in d else "0") + \
           ("1" if "M" in d else "0")


def assemble(lines):
    """Return (list_of_16bit_strings, labels_dict, variables_dict)."""
    symbols = dict(PREDEFINED)
    labels, variables, program = {}, {}, []

    # ---- Pass 1: labels ----
    rom_addr = 0
    for n, raw in enumerate(lines, 1):
        t = clean(raw)
        if not t:
            continue
        if t.startswith("("):
            if not t.endswith(")") or len(t) < 3:
                raise AsmError("Line %d: bad label '%s'" % (n, t))
            name = t[1:-1]
            if name in labels:
                raise AsmError("Line %d: label '%s' defined twice" % (n, name))
            symbols[name] = rom_addr
            labels[name] = rom_addr
        else:
            program.append((n, t))
            rom_addr += 1

    # ---- Pass 2: translate ----
    next_var = 16
    out = []
    for n, t in program:
        if t[0] == "@":
            s = t[1:]
            if not s:
                raise AsmError("Line %d: empty @ instruction" % n)
            if s.isdigit():
                val = int(s)
                if val > 32767:
                    raise AsmError("Line %d: address %d too large" % (n, val))
            else:
                if s not in symbols:
                    symbols[s] = next_var
                    variables[s] = next_var
                    next_var += 1
                val = symbols[s]
            out.append(format(val, "016b"))
        else:
            dest, jump, comp = "", "", t
            if "=" in comp:
                dest, comp = comp.split("=", 1)
            if ";" in comp:
                comp, jump = comp.split(";", 1)
            try:
                if comp not in COMP:
                    raise AsmError("invalid computation '%s'" % comp)
                if jump not in JUMP:
                    raise AsmError("invalid jump '%s'" % jump)
                out.append("111" + COMP[comp] + dest_bits(dest) + JUMP[jump])
            except AsmError as e:
                raise AsmError("Line %d: %s" % (n, e))
    return out, labels, variables


def write_symbols(path, labels, variables):
    with open(path, "w") as f:
        f.write("# type     name                 address\n")
        for name, addr in labels.items():
            f.write("label     %-20s %d\n" % (name, addr))
        for name, addr in variables.items():
            f.write("variable  %-20s %d\n" % (name, addr))


def main():
    if len(sys.argv) != 2 or not sys.argv[1].endswith(".asm"):
        print("Usage: python assembler.py Prog.asm")
        sys.exit(1)
    src = sys.argv[1]
    with open(src) as f:
        lines = f.read().splitlines()
    try:
        binary, labels, variables = assemble(lines)
    except AsmError as e:
        print("Error:", e)
        sys.exit(1)
    dst = src[:-4] + ".hack"
    with open(dst, "w") as f:
        f.write("\n".join(binary) + "\n")
    write_symbols(os.path.join(os.path.dirname(os.path.abspath(dst)), "symbols.txt"),
                  labels, variables)
    print("Wrote %s (%d instructions) and symbols.txt" % (dst, len(binary)))


if __name__ == "__main__":
    main()