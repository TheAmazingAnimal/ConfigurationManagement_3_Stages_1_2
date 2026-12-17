"""Ассемблер УВМ: перевод программы в промежуточное представление."""

import argparse
import csv
import sys

from spec import FIELDS, OPCODES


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

    fields = list(FIELDS[name])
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


def format_fields(command):
    """Вернуть поля команды в виде 'A=33, B=241, C=940'."""
    fields = FIELDS[command["name"]]
    return ", ".join(f"{field}={command[field]}" for field in fields)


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
    except (OSError, ValueError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1

    if args.test:
        for command in program:
            print(format_fields(command))
    return 0


if __name__ == "__main__":
    sys.exit(main())
