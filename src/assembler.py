"""Ассемблер УВМ.

Текст программы переводится в промежуточное представление (список
словарей), а затем в машинный код, который записывается в файл.
"""

import argparse
import csv
import sys

from spec import COMMAND_SIZE, LAYOUTS, OPCODES


def parse_number(text, line_number):
    """Превратить текст в целое число или сообщить об ошибке."""
    try:
        return int(text)
    except ValueError:
        raise ValueError(
            f"строка {line_number}: '{text.strip()}' не является числом"
        ) from None


def parse_command(row, line_number):
    """Превратить строку CSV в словарь с именем и полями команды."""
    name = row[0].strip().lower()
    if name not in OPCODES:
        raise ValueError(
            f"строка {line_number}: неизвестная команда '{name}'")

    fields = list(LAYOUTS[name])
    fields.remove("A")
    values = row[1:]
    if len(values) != len(fields):
        raise ValueError(
            f"строка {line_number}: для '{name}' нужно аргументов: "
            f"{len(fields)}, получено: {len(values)}")

    command = {"name": name, "A": OPCODES[name]}
    for field, value in zip(fields, values):
        command[field] = parse_number(value, line_number)
    return command


def parse_program(text):
    """Превратить текст программы в список словарей-команд.

    Пустые строки и строки, начинающиеся с символа #, пропускаются.
    """
    program = []
    rows = csv.reader(text.splitlines())
    for line_number, row in enumerate(rows, start=1):
        line = ",".join(row).strip()
        if line and not line.startswith("#"):
            program.append(parse_command(row, line_number))
    return program


def encode_command(command):
    """Превратить словарь-команду в 12 байт машинного кода.

    Каждое поле сдвигается к своему первому биту и добавляется
    к общему числу. Младший байт числа записывается первым.
    """
    name = command["name"]
    number = 0
    for field, (start, size) in LAYOUTS[name].items():
        value = command[field]
        limit = 2 ** size
        if value < 0 or value >= limit:
            raise ValueError(
                f"команда '{name}': поле {field}={value} "
                f"должно быть от 0 до {limit - 1}")
        number = number | (value << start)
    return number.to_bytes(COMMAND_SIZE, "little")


def assemble(program):
    """Превратить список команд в машинный код всей программы."""
    code = b""
    for command in program:
        code += encode_command(command)
    return code


def format_bytes(data):
    """Вернуть байты в виде '0x61, 0x3C, 0x00'."""
    return ", ".join(f"0x{byte:02X}" for byte in data)


def print_code(code):
    """Вывести машинный код: одна команда на строке."""
    for start in range(0, len(code), COMMAND_SIZE):
        print(format_bytes(code[start:start + COMMAND_SIZE]))


def parse_arguments():
    """Прочитать аргументы командной строки."""
    parser = argparse.ArgumentParser(description="Ассемблер УВМ")
    parser.add_argument("source", help="исходный файл программы (CSV)")
    parser.add_argument("output", help="двоичный файл-результат")
    parser.add_argument("--test", action="store_true",
                        help="режим тестирования")
    return parser.parse_args()


def main():
    """Запустить ассемблер и вернуть код завершения."""
    args = parse_arguments()
    try:
        with open(args.source, encoding="utf-8") as file:
            program = parse_program(file.read())
        code = assemble(program)
        with open(args.output, "wb") as file:
            file.write(code)
    except (OSError, ValueError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1

    if args.test:
        print_code(code)
    print(f"Размер двоичного файла: {len(code)} байт")
    return 0


if __name__ == "__main__":
    sys.exit(main())
