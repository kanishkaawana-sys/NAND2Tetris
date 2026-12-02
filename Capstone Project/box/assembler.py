
#!/usr/bin/env python3

import os
import re
import sys

# K = 04
# K mod 3 = 1
# Custom feature: Line-numbered error reporting

COMP = {
    "0": "0101010", "1": "0111111", "-1": "0111010",
    "D": "0001100", "A": "0110000", "!D": "0001101",
    "!A": "0110001", "-D": "0001111", "-A": "0110011",
    "D+1": "0011111", "A+1": "0110111", "D-1": "0001110",
    "A-1": "0110010", "D+A": "0000010", "D-A": "0010011",
    "A-D": "0000111", "D&A": "0000000", "D|A": "0010101",
    "M": "1110000", "!M": "1110001", "-M": "1110011",
    "M+1": "1110111", "M-1": "1110010", "D+M": "1000010",
    "D-M": "1010011", "M-D": "1000111", "D&M": "1000000",
    "D|M": "1010101"
}

DEST = {
    "null": "000", "M": "001", "D": "010", "MD": "011",
    "A": "100", "AM": "101", "AD": "110", "AMD": "111"
}

JUMP = {
    "null": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
    "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"
}

SYMBOL_RE = re.compile(r"^[A-Za-z_.$:][A-Za-z0-9_.$:]*$")


def init_symbol_table():
    table = {
        "SP": 0, "LCL": 1, "ARG": 2,
        "THIS": 3, "THAT": 4,
        "SCREEN": 16384, "KBD": 24576
    }

    for i in range(16):
        table["R" + str(i)] = i

    return table


def clean_line(line):
    line = line.split("//")[0]
    return re.sub(r"\s+", "", line)


def first_pass(lines):
    symbols = init_symbol_table()
    instructions = []
    rom_address = 0

    for line_num, raw in enumerate(lines, start=1):
        line = clean_line(raw)

        if not line:
            continue

        if line.startswith("(") or line.endswith(")"):
            if not (line.startswith("(") and line.endswith(")")):
                raise ValueError(
                    f"Line {line_num}: Invalid instruction"
                )

            name = line[1:-1]

            if not SYMBOL_RE.fullmatch(name) or name in symbols:
                raise ValueError(
                    f"Line {line_num}: Invalid instruction"
                )

            symbols[name] = rom_address

        else:
            instructions.append((line_num, line))
            rom_address += 1

    return symbols, instructions


def encode_a_instruction(address):
    if not 0 <= address <= 32767:
        raise ValueError()

    return "0" + format(address, "015b")


def encode_c_instruction(line):
    dest, jump = "null", "null"
    rest = line

    if "=" in rest:
        dest, rest = rest.split("=", 1)

    if ";" in rest:
        rest, jump = rest.split(";", 1)

    comp = rest

    if comp not in COMP or dest not in DEST or jump not in JUMP:
        raise ValueError()

    return "111" + COMP[comp] + DEST[dest] + JUMP[jump]


def second_pass(instructions, symbols):
    next_var_address = 16
    output = []

    for line_num, line in instructions:
        try:
            if line.startswith("@"):
                value = line[1:]

                if re.fullmatch(r"[0-9]+", value):
                    address = int(value)

                elif SYMBOL_RE.fullmatch(value):
                    if value not in symbols:
                        symbols[value] = next_var_address
                        next_var_address += 1

                    address = symbols[value]

                else:
                    raise ValueError()

                output.append(encode_a_instruction(address))

            else:
                output.append(encode_c_instruction(line))

        except ValueError:
            raise ValueError(
                f"Line {line_num}: Invalid instruction"
            ) from None

    return output


def main():
    if len(sys.argv) != 2:
        print("Usage: python assembler.py Program.asm")
        sys.exit(1)

    asm_path = sys.argv[1]

    try:
        with open(asm_path, "r", encoding="utf-8") as f:
            lines = f.read().splitlines()

        symbols, instructions = first_pass(lines)
        binary = second_pass(instructions, symbols)

    except (OSError, ValueError) as err:
        print(err)
        sys.exit(1)

    hack_path = os.path.splitext(asm_path)[0] + ".hack"

    with open(hack_path, "w", newline="\n") as f:
        for word in binary:
            f.write(word + "\n")

    print(f"Assembled {len(binary)} instructions -> {hack_path}")


if __name__ == "__main__":
    main()
