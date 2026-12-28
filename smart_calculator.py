"""Core mathematical engine, recursive-descent expression parser, and history storage."""

import math
import os
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HISTORY_FILE = os.path.join(BASE_DIR, "calc_history.txt")
last_ans = None

BINARY_OPERATORS = {"+", "-", "*", "/", "//", "**", "%"}
SCIENTIFIC_OPERATORS = {"sqrt", "cbrt", "fact", "sin", "cos", "tan", "log", "ln", "abs"}
CONSTANTS = {"pi", "e"}
VALID_ANGLE_MODES = {"DEG", "RAD"}

TOKEN_REGEX = re.compile(
    r"""
    \s*(?:
        (?P<NUMBER>(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)
        | (?P<OP>//|\*\*|[+\-*/%()])
        | (?P<IDENT>[a-zA-Z_][a-zA-Z0-9_]*)
        | (?P<MISMATCH>.)
    )
    """,
    re.VERBOSE,
)


def resolve_value(token):
    """Convert a numeric literal, constant ('pi', 'e'), or 'ans' into a finite float."""
    if token == "ans":
        if last_ans is None:
            raise ValueError("No previous answer ('ans') is available yet.")
        value = float(last_ans)
    elif token == "pi":
        value = math.pi
    elif token == "e":
        value = math.e
    else:
        try:
            value = float(token)
        except (TypeError, ValueError):
            raise ValueError(f"'{token}' is not a valid number.") from None

    if not math.isfinite(value):
        raise ValueError("Please enter a finite number (not infinity or NaN).")

    return value


def _normalize_result(value):
    """Clean floating-point representation noise while preserving integers."""
    if isinstance(value, complex):
        raise ValueError("Complex results are not supported by this calculator.")

    if isinstance(value, int) and not isinstance(value, bool):
        if value.bit_length() > 4096:
            raise OverflowError("Result is too large to represent.")
        return value

    if not math.isfinite(value):
        raise OverflowError("Result is too large to represent.")

    if abs(value) < 1e-14:
        return 0.0

    cleaned = float(f"{value:.12g}")
    return 0.0 if cleaned == 0 else cleaned


def tokenize(expr):
    """Tokenize a mathematical expression into numbers, operators, and identifiers."""
    if not expr or not expr.strip():
        return []

    tokens = []
    for match in TOKEN_REGEX.finditer(expr):
        kind = match.lastgroup
        value = match.group(kind)
        if kind == "MISMATCH":
            raise ValueError(f"Unexpected character '{value}' in expression.")
        if kind == "IDENT":
            ident = value.lower()
            if ident not in SCIENTIFIC_OPERATORS and ident not in CONSTANTS and ident != "ans":
                raise ValueError(f"Unknown function or identifier '{value}'.")
            tokens.append(ident)
        else:
            tokens.append(value)

    return tokens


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

    return _normalize_result(result)


def calculate_scientific(op, a, angle_mode="DEG"):
    """Perform scientific mathematical operations in DEG or RAD angle mode."""
    mode = (angle_mode or "DEG").upper()
    if mode not in VALID_ANGLE_MODES:
        raise ValueError(f"Unsupported angle mode '{angle_mode}'. Use DEG or RAD.")

    if op == "sqrt":
        if a < 0:
            raise ValueError("Cannot take the square root of a negative number.")
        result = math.sqrt(a)
    elif op == "cbrt":
        result = math.copysign(abs(a) ** (1.0 / 3.0), a)
    elif op == "fact":
        if not float(a).is_integer() or a < 0:
            raise ValueError("Factorial requires a non-negative whole number.")
        if a > 1000:
            raise OverflowError("Factorial input is too large (max 1000).")
        result = math.factorial(int(a))
    elif op == "sin":
        angle = math.radians(a) if mode == "DEG" else a
        result = math.sin(angle)
    elif op == "cos":
        angle = math.radians(a) if mode == "DEG" else a
        result = math.cos(angle)
    elif op == "tan":
        angle = math.radians(a) if mode == "DEG" else a
        if abs(math.cos(angle)) < 1e-12:
            raise ValueError("Tangent is undefined at this angle.")
        result = math.tan(angle)
    elif op == "log":
        if a <= 0:
            raise ValueError("Logarithm requires a positive number.")
        result = math.log10(a)
    elif op == "ln":
        if a <= 0:
            raise ValueError("Natural logarithm requires a positive number.")
        result = math.log(a)
    elif op == "abs":
        result = abs(a)
    else:
        raise ValueError(f"Unsupported scientific operation: {op}")

    return _normalize_result(result)


class _ExpressionParser:
    """Safe recursive-descent parser supporting PEMDAS, parentheses, and functions."""

    def __init__(self, tokens, angle_mode="DEG"):
        self.tokens = tokens
        self.pos = 0
        self.angle_mode = angle_mode

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def consume(self, expected=None):
        tok = self.peek()
        if expected is not None and tok != expected:
            raise ValueError(f"Expected '{expected}', got '{tok or 'end of expression'}'.")
        self.pos += 1
        return tok

    def parse(self):
        if not self.tokens:
            raise ValueError("Please enter an expression to calculate.")
        value = self.parse_expr()
        if self.peek() is not None:
            raise ValueError(f"Unexpected token '{self.peek()}' in expression.")
        return value

    def parse_expr(self):
        left = self.parse_term()
        while self.peek() in {"+", "-"}:
            op = self.consume()
            right = self.parse_term()
            left = calculate_binary(left, op, right)
        return left

    def parse_term(self):
        left = self.parse_power()
        while self.peek() in {"*", "/", "//", "%"}:
            op = self.consume()
            right = self.parse_power()
            left = calculate_binary(left, op, right)
        return left

    def parse_power(self):
        base = self.parse_unary()
        if self.peek() == "**":
            op = self.consume()
            exponent = self.parse_power()
            return calculate_binary(base, op, exponent)
        return base

    def parse_unary(self):
        if self.peek() in {"+", "-"}:
            op = self.consume()
            val = self.parse_unary()
            return val if op == "+" else -val
        return self.parse_primary()

    def parse_primary(self):
        tok = self.peek()
        if tok is None:
            raise ValueError("Incomplete expression: missing operand.")

        if tok == "(":
            self.consume("(")
            val = self.parse_expr()
            self.consume(")")
            return val

        if tok in SCIENTIFIC_OPERATORS:
            func = self.consume()
            if self.peek() == "(":
                self.consume("(")
                arg = self.parse_expr()
                self.consume(")")
            else:
                arg = self.parse_unary()
            return calculate_scientific(func, arg, angle_mode=self.angle_mode)

        if tok in BINARY_OPERATORS or tok == ")":
            raise ValueError(f"Unexpected '{tok}' in expression.")

        self.consume()
        return resolve_value(tok)


def save_history(entry):
    """Append a formatted calculation record to the history file."""
    with open(HISTORY_FILE, "a", encoding="utf-8") as file:
        file.write(entry + "\n")


def get_history():
    """Return calculation history entries from the history file."""
    if not os.path.exists(HISTORY_FILE) or os.path.getsize(HISTORY_FILE) == 0:
        return []
    entries = []
    with open(HISTORY_FILE, "r", encoding="utf-8") as file:
        for line in file:
            raw = line.strip()
            if not raw:
                continue
            if " = " in raw:
                expr_part, result_part = raw.rsplit(" = ", 1)
                entries.append(
                    {"expression": expr_part, "result": result_part, "raw": raw}
                )
            else:
                entries.append({"expression": raw, "result": "", "raw": raw})
    return entries


def get_last_ans():
    """Return the current stored previous answer."""
    return last_ans


def clear_history():
    """Clear calculation history file and reset previous answer memory."""
    global last_ans
    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        file.write("")
    last_ans = None


def evaluate_expression(expr, angle_mode="DEG"):
    """Evaluate a calculator expression, update ans memory, and save history."""
    global last_ans
    if not expr or not expr.strip():
        raise ValueError("Please enter an expression to calculate.")

    mode = (angle_mode or "DEG").upper()
    if mode not in VALID_ANGLE_MODES:
        raise ValueError(f"Unsupported angle mode '{angle_mode}'. Use DEG or RAD.")

    tokens = tokenize(expr)
    if len(tokens) == 1 and (
        tokens[0] in BINARY_OPERATORS or tokens[0] in SCIENTIFIC_OPERATORS
    ):
        raise ValueError(
            f"Operator '{tokens[0]}' requires operand(s). Example: 10 + 5 or sqrt(16)."
        )

    result = _normalize_result(_ExpressionParser(tokens, angle_mode=mode).parse())
    expr_display = " ".join(expr.strip().split())
    record = f"{expr_display} = {result}"
    last_ans = result
    save_history(record)
    return {
        "expression": expr_display,
        "result": result,
        "record": record,
        "ans": last_ans,
        "angle_mode": mode,
    }
