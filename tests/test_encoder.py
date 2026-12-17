"""Тесты этапа 2: перевод команд в машинный код."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "src"))

from assembler import assemble, format_bytes, parse_program  # noqa: E402

SPEC_PROGRAM = ROOT / "programs" / "spec_test.csv"

EXPECTED_CODE = bytes([
    0x61, 0x3C, 0x00, 0x00, 0xD6, 0x01, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0xE0, 0x0E, 0xF6, 0x00, 0x80, 0x63, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x4A, 0x13, 0x00, 0x00, 0x8C, 0x01, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0xCE, 0x5B, 0x00, 0x80, 0xBA, 0x01, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
])


class TestEncoder(unittest.TestCase):
    """Проверки машинного кода."""

    def test_spec_program(self):
        """Байты всех команд совпадают с тестами спецификации."""
        text = SPEC_PROGRAM.read_text(encoding="utf-8")
        self.assertEqual(assemble(parse_program(text)), EXPECTED_CODE)

    def test_format_bytes(self):
        """Байты выводятся в том же виде, что в спецификации."""
        self.assertEqual(format_bytes(b"\x61\x3c\x00"), "0x61, 0x3C, 0x00")

    def test_biggest_value(self):
        """Наибольшее значение помещается в поле."""
        self.assertEqual(len(assemble(parse_program("read,255,0,0"))), 12)

    def test_value_out_of_range(self):
        """Слишком большое и отрицательное значения вызывают ошибку."""
        for line in ("read,256,0,0", "load,0,-1"):
            with self.assertRaisesRegex(ValueError, "должно быть от 0"):
                assemble(parse_program(line))


if __name__ == "__main__":
    unittest.main()
