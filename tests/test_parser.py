"""Тесты этапа 1: перевод текста в промежуточное представление."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "src"))

from assembler import format_fields, parse_program  # noqa: E402

SPEC_PROGRAM = ROOT / "programs" / "spec_test.csv"

EXPECTED_PROGRAM = [
    {"name": "load", "A": 33, "B": 241, "C": 940},
    {"name": "read", "A": 32, "B": 59, "C": 984, "D": 199},
    {"name": "write", "A": 10, "B": 77, "C": 792},
    {"name": "sgn", "A": 14, "B": 367, "C": 885},
]


class TestParser(unittest.TestCase):
    """Проверки разбора программы."""

    def test_spec_program(self):
        """Поля всех команд совпадают с тестами спецификации."""
        text = SPEC_PROGRAM.read_text(encoding="utf-8")
        self.assertEqual(parse_program(text), EXPECTED_PROGRAM)

    def test_format_fields(self):
        """Поля выводятся в том же виде, что в спецификации."""
        self.assertEqual(format_fields(EXPECTED_PROGRAM[1]),
                         "A=32, B=59, C=984, D=199")

    def test_comments_and_empty_lines(self):
        """Комментарии и пустые строки пропускаются."""
        program = parse_program("# комментарий, с запятой\n\n  \nsgn,1,2\n")
        self.assertEqual(len(program), 1)

    def test_unknown_command(self):
        """Неизвестная команда вызывает ошибку с номером строки."""
        with self.assertRaisesRegex(ValueError, "строка 2"):
            parse_program("load,1,2\njump,1,2")

    def test_wrong_argument_count(self):
        """Неверное число аргументов вызывает ошибку."""
        with self.assertRaisesRegex(ValueError, "нужно аргументов: 3"):
            parse_program("read,1,2")

    def test_not_a_number(self):
        """Текст вместо числа вызывает ошибку."""
        with self.assertRaisesRegex(ValueError, "не является числом"):
            parse_program("load,abc,2")


if __name__ == "__main__":
    unittest.main()
