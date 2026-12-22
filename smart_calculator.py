import math
import os
import re

HISTORY_FILE = "calc_history.txt"
last_ans = None

# Supports integers, decimals and scientific notation.
NUMBER_PATTERN = r"-?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?"
VALUE_PATTERN = rf"(?:{NUMBER_PATTERN}|ans)"

BINARY_OPERATORS = {"+", "-", "*", "/", "//", "**", "%"}
SCIENTIFIC_OPERATORS = {"sqrt", "fact", "sin", "cos", "log"}


def resolve_value(token):
    """Convert a number or 'ans' into a finite float."""

    if token == "ans":
        if last_ans is None:
            raise ValueError("No previous answer ('ans') is available yet.")
        value = float(last_ans)
    else:
        try:
            value = float(token)
        except (TypeError, ValueError):
            raise ValueError(f"'{token}' is not a valid number.") from None

    if not math.isfinite(value):
        raise ValueError("Please enter a finite number (not infinity or NaN).")

    return value


def parse_number(prompt_text):
    """Prompt for a number or 'ans' in guided mode."""
    return resolve_value(input(prompt_text).strip().lower())


def tokenize(expr):
    """Strictly parse calculator expressions."""

    expr = expr.strip().lower()
    # Single operators.
    if re.fullmatch(r"(?:sqrt|fact|sin|cos|log|//|\*\*|[+\-*/%])", expr):
        return [expr]

    # Scientific expressions with parentheses or spaces.
    sci_match = re.fullmatch(
        rf"(sqrt|fact|sin|cos|log)\s+(?:"
        rf"\(\s*({VALUE_PATTERN})\s*\)"
        rf"|({VALUE_PATTERN}))",
        expr,
    )

    if sci_match:
        return [sci_match.group(1), sci_match.group(2) or sci_match.group(3)]

    # Scientific expressions without spaces.
    sci_match = re.fullmatch(
        rf"(sqrt|fact|sin|cos|log)\s*" rf"\(\s*({VALUE_PATTERN})\s*\)", expr
    )

    if sci_match:
        return [sci_match.group(1), sci_match.group(2)]

    # Two-number expressions.
    bin_match = re.fullmatch(
        rf"({VALUE_PATTERN})\s*" rf"(//|\*\*|[+\-*/%])\s*" rf"({VALUE_PATTERN})", expr
    )

    if bin_match:
        return [bin_match.group(1), bin_match.group(2), bin_match.group(3)]
    return []


def calculate_binary(a, op, b):
    """Perform binary mathematical operations."""
    if op == "+":
        result = a + b
    elif op == "-":
        result = a - b
    elif op == "*":
        result = a * b
    elif op == "/":
        result = a / b
    elif op == "//":
        result = a // b
    elif op == "**":
        result = a**b
    elif op == "%":
        result = a % b
    else:
        raise ValueError(f"Unsupported operator: {op}")

    # Calculator supports real numbers only.
    if isinstance(result, complex):
        raise ValueError("Complex results are not supported by this calculator.")

    if not math.isfinite(result):
        raise OverflowError("Result is too large to represent.")
    return result


def calculate_scientific(op, a):
    """Perform scientific mathematical operations."""
    if op == "sqrt":
        if a < 0:
            raise ValueError("Cannot take the square root of a negative number.")
        result = math.sqrt(a)
    elif op == "fact":
        if not a.is_integer() or a < 0:
            raise ValueError("Factorial requires a non-negative whole number.")
        result = math.factorial(int(a))

    elif op == "sin":
        # Input angle is in degrees.
        result = math.sin(math.radians(a))

    elif op == "cos":
        # Input angle is in degrees.
        result = math.cos(math.radians(a))

    elif op == "log":
        if a <= 0:
            raise ValueError("Logarithm requires a positive number.")
        result = math.log10(a)
    else:
        raise ValueError(f"Unsupported scientific operation: {op}")

    if isinstance(result, float) and not math.isfinite(result):
        raise OverflowError("Result is too large to represent.")
    return result


def save_history(entry):
    """Save calculation to history file."""
    with open(HISTORY_FILE, "a", encoding="utf-8") as file:
        file.write(entry + "\n")

def show_history():
    """Display previous calculations."""
    if not os.path.exists(HISTORY_FILE) or os.path.getsize(HISTORY_FILE) == 0:
        print("History is empty.")
        return
    with open(HISTORY_FILE, "r", encoding="utf-8") as file:
        print("\n--- Calculation History ---")
        print(file.read().strip())
        print("---------------------------")


def clear_history():
    """Clear calculation history and reset previous answer."""
    global last_ans
    if not os.path.exists(HISTORY_FILE) or os.path.getsize(HISTORY_FILE) == 0:
        print("History is already empty.")
        return
    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        file.write("")
    last_ans = None
    print("History cleared.")


def print_menu():
    """Display calculator menu."""
    print("\n================ SMART CALCULATOR ================")
    print("Two-number ops : +  |  -  |  *  |  /  |  //  |  **  |  %")
    print("Scientific ops : sqrt  |  fact  |  sin  |  cos  |  log")
    print("Quick mode     : 10+5, 10 + 5, sqrt 16, sqrt(16)")
    print("Memory         : Type 'ans' to reuse the last result")
    print("Commands       : h (history)  |  c (clear)  |  " "q (quit)  |  menu")
    print("Trig functions : sin and cos use degrees")
    print("==================================================")


def main():
    """Main calculator application."""
    global last_ans
    print_menu()
    while True:
        try:
            user_input = input("\nEnter operation or expression: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\nCalculator closed. Goodbye!")
            break

        if not user_input:
            continue
        # Utility commands.
        if user_input in {"q", "quit", "exit"}:
            print("Calculator closed. Goodbye!")
            break
        if user_input in {"h", "history"}:
            show_history()
            continue
        if user_input in {"c", "clear"}:
            clear_history()
            continue
        if user_input in {"menu", "help"}:
            print_menu()
            continue
        tokens = tokenize(user_input)

        if not tokens:
            print("Invalid input. Type 'menu' to see supported operations.")
            continue

        try:

            # Quick mode: Two-number operations.
            if len(tokens) == 3:
                num1, op, num2 = tokens
                a = resolve_value(num1)
                b = resolve_value(num2)
                result = calculate_binary(a, op, b)
                record = f"{a} {op} {b} = {result}"
            # Quick mode: Scientific operations.
            elif len(tokens) == 2:
                op, num = tokens
                a = resolve_value(num)
                result = calculate_scientific(op, a)
                record = f"{op}({a}) = {result}"
            # Guided mode: Two-number operations.
            elif len(tokens) == 1 and tokens[0] in BINARY_OPERATORS:
                op = tokens[0]
                a = parse_number("Enter first number (or 'ans'): ")
                b = parse_number("Enter second number (or 'ans'): ")
                result = calculate_binary(a, op, b)
                record = f"{a} {op} {b} = {result}"
            # Guided mode: Scientific operations.
            elif len(tokens) == 1 and tokens[0] in SCIENTIFIC_OPERATORS:
                op = tokens[0]
                a = parse_number("Enter number (or 'ans'): ")
                result = calculate_scientific(op, a)
                record = f"{op}({a}) = {result}"
            else:
                print("Invalid input. Type 'menu' to see supported operations.")
                continue
            # Update memory and save successful calculation.
            last_ans = result
            print(f"Result: {record}")
            save_history(record)
        except ValueError as err:
            print(f"Input Error: {err}")
        except ZeroDivisionError:
            print("Math Error: Division or modulo by zero is not allowed.")
        except OverflowError as err:
            print(f"Math Error: {err}")

if __name__ == "__main__":
    main()
