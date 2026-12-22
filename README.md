# 🧮 Smart Scientific Calculator

A Python-based **Smart Scientific Calculator** built with a Command-Line Interface (CLI). It supports basic arithmetic, scientific mathematical operations, quick expression parsing, previous-answer memory, input validation, and persistent calculation history.

## 📑 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Supported Operations](#-supported-operations)
- [Technologies Used](#-technologies-used)
- [Project Structure](#-project-structure)
- [Installation and Setup](#-installation-and-setup)
- [How to Use](#-how-to-use)
- [Example Usage](#-example-usage)
- [Error Handling](#-error-handling)
- [Future Improvements](#-future-improvements)
- [License](#-license)
- [Author](#-author)

## 📌 Overview

Smart Scientific Calculator is a command-line calculator developed using Python. It provides basic arithmetic and scientific mathematical operations through both guided input and quick expression modes.

The calculator also includes an `ans` memory feature that allows users to reuse the previous calculation result without entering it again.

Calculation history is automatically saved in a text file (`calc_history.txt`), allowing users to review previous calculations even after restarting the application.

## ✨ Features

- ➕ **Basic Arithmetic Operations:** Supports addition, subtraction, multiplication, division, floor division, exponentiation, and modulo.
- 🔬 **Scientific Calculations:** Includes square root, factorial, sine, cosine, and logarithm operations.
- ⚡ **Quick Expression Mode:** Calculate expressions directly, such as `10+5`, `20 / 4`, `sqrt(16)`, and `fact 5`.
- 🧠 **Previous Answer Memory:** Reuse the previous successful result by typing `ans`.
- 📜 **Calculation History:** Automatically saves successful calculations in `calc_history.txt`.
- 🗑️ **Clear History:** Clear saved calculations and reset the previous answer.
- 🛡️ **Input Validation:** Handles invalid expressions, non-finite numbers, and unsupported mathematical operations.
- 📐 **Degree-Based Trigonometry:** Sine and cosine functions accept angles in degrees.
- 🔄 **Interactive Menu:** Provides commands to view help, access history, clear history, and exit the calculator.

## 🔢 Supported Operations

### Basic Arithmetic

| Operator | Operation | Example |
|---|---|---|
| `+` | Addition | `10 + 5` |
| `-` | Subtraction | `10 - 5` |
| `*` | Multiplication | `10 * 5` |
| `/` | Division | `10 / 5` |
| `//` | Floor Division | `10 // 3` |
| `**` | Exponentiation | `2 ** 3` |
| `%` | Modulo | `10 % 3` |

### Scientific Operations

| Function | Operation | Example |
|---|---|---|
| `sqrt` | Square Root | `sqrt(25)` |
| `fact` | Factorial | `fact 5` |
| `sin` | Sine (Degrees) | `sin 30` |
| `cos` | Cosine (Degrees) | `cos 60` |
| `log` | Base-10 Logarithm | `log 100` |

### Utility Commands

| Command | Description |
|---|---|
| `ans` | Reuse the previous calculation result |
| `h` or `history` | Display calculation history |
| `c` or `clear` | Clear calculation history |
| `menu` or `help` | Display the calculator menu |
| `q`, `quit`, or `exit` | Close the calculator |

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python 3 | Core programming language |
| `math` | Mathematical and scientific operations |
| `os` | History file management |
| `re` | Expression parsing and input validation |

**Note:** This project uses Python's built-in standard library. No external packages are required.

## 📂 Project Structure

```text
smart-scientific-calculator/
│
├── smart_calculator.py    # Main calculator application
├── calc_history.txt       # Automatically generated calculation history
├── README.md              # Project documentation
├── LICENSE                # MIT License
└── .gitignore             # Git ignored files
```

## 🚀 Installation and Setup

### Prerequisites

- Python 3.x installed on your system.
- Git installed (optional, for cloning the repository).

### 1. Clone the Repository

```bash
git clone https://github.com/rrrsahil/smart-scientific-calculator.git
```

### 2. Navigate to the Project Directory

```bash
cd smart-scientific-calculator
```

### 3. Run the Calculator

```bash
python smart_calculator.py
```

**Note:** On some systems, you may need to use `python3` instead of `python`.

## 🕹️ How to Use

1. Run the Python script.
2. View the available operations in the interactive menu.
3. Enter a mathematical expression or an operator.
4. For guided mode, enter the requested numbers when prompted.
5. View the calculation result.
6. Use `ans` to reuse your previous successful result.
7. Use `history` to review previous calculations.
8. Use `clear` to delete the saved history.
9. Type `q` to exit the calculator.

## 💻 Example Usage

### Quick Expression Mode

```text
Enter operation or expression: 10 + 5
Result: 10.0 + 5.0 = 15.0

Enter operation or expression: sqrt(25)
Result: sqrt(25.0) = 5.0

Enter operation or expression: 2 ** 3
Result: 2.0 ** 3.0 = 8.0
```

### Scientific Calculations

```text
Enter operation or expression: sin 30
Result: sin(30.0) = 0.49999999999999994

Enter operation or expression: fact 5
Result: fact(5.0) = 120
```

### Previous Answer Memory

```text
Enter operation or expression: 10 + 20
Result: 10.0 + 20.0 = 30.0

Enter operation or expression: ans * 2
Result: 30.0 * 2.0 = 60.0
```

### Calculation History

```text
Enter operation or expression: history

--- Calculation History ---
10.0 + 20.0 = 30.0
30.0 * 2.0 = 60.0
---------------------------
```

## 🛡️ Error Handling

The calculator handles several invalid inputs and mathematical errors:

- Division or modulo by zero.
- Invalid mathematical expressions.
- Negative numbers for square root.
- Negative or non-integer factorial inputs.
- Non-positive logarithm inputs.
- Complex number results.
- Infinite and NaN inputs.
- Mathematical overflow.

Invalid calculations do not consume or update the previous successful answer.

## 🔮 Future Improvements

- Add a graphical user interface (GUI).
- Implement a scientific calculator interface with buttons.
- Add support for parentheses and complex mathematical expressions.
- Support additional scientific functions such as tangent, natural logarithm, and inverse trigonometric functions.
- Add calculation history timestamps.
- Improve result formatting and precision controls.
- Add unit testing for mathematical operations and input validation.

## 📄 License

This project is licensed under the [MIT License](LICENSE).

## 👨‍💻 Author

**Alok Pandit**

GitHub: [@rrrsahil](https://github.com/rrrsahil)

---

If you find this project useful, consider giving it a ⭐ on GitHub!