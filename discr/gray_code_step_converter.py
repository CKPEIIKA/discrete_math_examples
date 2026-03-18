"""
Пошаговый конвертер кода Грея в обе стороны:
- двоичный код -> код Грея
- код Грея -> двоичный код

Источник:
Frank Gray, "Pulse Code Communication", US Patent US2632058A (1953).
https://patents.google.com/patent/US2632058A/en
"""

from typing import List, Tuple
import sys


def validate_bit_string(bits: str) -> None:
    """Проверяет, что строка состоит только из 0 и 1."""
    if not bits:
        raise ValueError("Пустая строка битов недопустима.")
    if any(ch not in ("0", "1") for ch in bits):
        raise ValueError(f"Строка должна содержать только 0/1, получено: {bits!r}")


def xor_bit(a: str, b: str) -> str:
    """Операция «исключающее ИЛИ» (XOR) для одного бита в символьном виде."""
    return "1" if a != b else "0"


def binary_to_gray_steps(binary: str) -> Tuple[str, List[str]]:
    """
    Пошагово преобразует двоичный код в код Грея.

    Формула:
    - g0 = b0
    - gi = b(i-1) XOR bi
    """
    validate_bit_string(binary)
    steps: List[str] = []

    gray_bits: List[str] = [binary[0]]
    steps.append(f"g0 = b0 = {binary[0]}")

    for i in range(1, len(binary)):
        g = xor_bit(binary[i - 1], binary[i])
        gray_bits.append(g)
        steps.append(f"g{i} = b{i-1} XOR b{i} = {binary[i-1]} XOR {binary[i]} = {g}")

    return "".join(gray_bits), steps


def gray_to_binary_steps(gray: str) -> Tuple[str, List[str]]:
    """
    Пошагово преобразует код Грея в двоичный код.

    Формула:
    - b0 = g0
    - bi = b(i-1) XOR gi
    """
    validate_bit_string(gray)
    steps: List[str] = []

    binary_bits: List[str] = [gray[0]]
    steps.append(f"b0 = g0 = {gray[0]}")

    for i in range(1, len(gray)):
        b = xor_bit(binary_bits[i - 1], gray[i])
        binary_bits.append(b)
        steps.append(f"b{i} = b{i-1} XOR g{i} = {binary_bits[i-1]} XOR {gray[i]} = {b}")

    return "".join(binary_bits), steps


def print_steps(title: str, source: str, result: str, steps: List[str]) -> None:
    """Печатает подробные шаги преобразования."""
    print(f"\n=== {title} ===")
    print(f"Вход:  {source}")
    for line in steps:
        print("  " + line)
    print(f"Выход: {result}")


def run_example() -> None:
    """Демонстрация в обе стороны."""
    binary = "101101"
    gray = "111011"

    out_gray, steps_bg = binary_to_gray_steps(binary)
    print_steps("Преобразование: двоичный код -> код Грея", binary, out_gray, steps_bg)

    out_binary, steps_gb = gray_to_binary_steps(gray)
    print_steps("Преобразование: код Грея -> двоичный код", gray, out_binary, steps_gb)


def run_cli(args: List[str]) -> None:
    """
    Режим командной строки (CLI):
    - python ... bg 101101   (двоичный -> Грей)
    - python ... gb 111011   (Грей -> двоичный)
    - python ... both 101101 (оба направления)
    """
    if len(args) < 2:
        run_example()
        return

    mode = args[0].lower()
    bits = args[1]

    if mode == "bg":
        out, steps = binary_to_gray_steps(bits)
        print_steps("Преобразование: двоичный код -> код Грея", bits, out, steps)
        return

    if mode == "gb":
        out, steps = gray_to_binary_steps(bits)
        print_steps("Преобразование: код Грея -> двоичный код", bits, out, steps)
        return

    if mode == "both":
        out_gray, steps_bg = binary_to_gray_steps(bits)
        print_steps("Преобразование: двоичный код -> код Грея", bits, out_gray, steps_bg)
        back_bin, steps_gb = gray_to_binary_steps(out_gray)
        print_steps("Проверка обратным ходом: код Грея -> двоичный код", out_gray, back_bin, steps_gb)
        return

    raise ValueError("Режим должен быть одним из: bg, gb, both.")


def main() -> None:
    """Точка входа."""
    run_cli(sys.argv[1:])


if __name__ == "__main__":
    main()
