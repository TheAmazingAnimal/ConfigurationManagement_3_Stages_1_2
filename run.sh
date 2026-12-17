#!/bin/sh
# Запуск тестов и программы с примерами из спецификации.
set -e
cd "$(dirname "$0")"
mkdir -p out
python3 -m unittest discover -s tests
python3 src/assembler.py programs/spec_test.csv out/spec_test.bin --test
