import argparse
import sys


parser = argparse.ArgumentParser(description="Demonstrate a CI pass or failure.")
parser.add_argument("--x", type=int, choices=(0, 1), default=1)
arguments = parser.parse_args()

if arguments.x == 1:
    print("Проверка пройдена: x равно 1.")
    sys.exit(0)

print("Проверка не пройдена: ожидалось x = 1, получено 0.")
sys.exit(1)
