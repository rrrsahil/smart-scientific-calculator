# Smart Scientific Calculator

A Python and Flask **Smart Scientific Calculator** web application with a dark-mode scientific interface, recursive-descent expression parser, `DEG` / `RAD` trigonometry modes, `ans` memory persistence, and calculation history synced with `calc_history.txt`.

## Table of Contents

- [Live Demo](#live-demo)
- [Screenshots](#screenshots)
- [Overview](#overview)
- [Features](#features)
- [Supported Operations](#supported-operations)
- [API Routes](#api-routes)
- [Project Structure](#project-structure)
- [Installation and Setup](#installation-and-setup)
- [Running Tests](#running-tests)
- [How to Use](#how-to-use)
- [Error Handling](#error-handling)
- [License](#license)
- [Author](#author)

## Live Demo

Try the deployed web app on Render:
[https://smart-scientific-calculator-02gx.onrender.com/](https://smart-scientific-calculator-02gx.onrender.com/)

## Screenshots

![Smart Scientific Calculator Web Interface](screenshot/calculator.png)

## Overview

Smart Scientific Calculator is structured cleanly into two Python layers:

- **`smart_calculator.py`**: Pure core math engine with a safe recursive-descent parser (full PEMDAS/BODMAS precedence, nested parentheses, constants, `ans` memory, and `calc_history.txt` persistence).
- **`app.py`**: Flask web server entry point that exposes the UI and JSON API routes powered by `smart_calculator.py`.

## Features

- **Chained & Nested Expressions:** Evaluate multi-operator expressions with parentheses (e.g., `(10 + 5) * 2`, `sqrt(9) + fact(4)`, `2 ** 3 ** 2`).
- **Basic Arithmetic:** Addition (`+`), subtraction (`-`), multiplication (`*`), division (`/`), floor division (`//`), exponentiation (`**`), and modulo (`%`).
- **Scientific Functions:** `sqrt`, `cbrt`, `fact`, `sin`, `cos`, `tan`, `log` (base-10), `ln` (natural log), `abs`, plus constants `pi` and `e`.
- **DEG / RAD Mode Toggle:** Switch trigonometric functions between Degrees (`DEG`) and Radians (`RAD`) directly from the header or keypad.
- **Terminal-Style Input & Shortcuts:** Press `Enter` to calculate, `ArrowUp` / `ArrowDown` to cycle through previous expressions, and one-click **Copy** on the LCD display.
- **Previous Answer Memory (`ans`):** Automatically stores the last successful calculation result in the live `Memory: Ans` badge.
- **Persistent Calculation History:** Logs successful calculations to `calc_history.txt` with click-to-reuse, `Shift+Click` to insert result, **Export (`.txt`)**, and **Clear History**.

## Supported Operations

### Binary Operators

| Operator | Operation | Example |
|---|---|---|
| `+` | Addition | `10 + 5` |
| `-` | Subtraction | `10 - 5` |
| `*` | Multiplication | `10 * 5` |
| `/` | Division | `10 / 5` |
| `//` | Floor Division | `10 // 3` |
| `**` | Exponentiation (right-associative) | `2 ** 3 ** 2` |
| `%` | Modulo | `10 % 3` |

### Scientific Functions & Constants

| Function / Constant | Description | Example |
|---|---|---|
| `sqrt` | Square Root | `sqrt(25)` |
| `cbrt` | Cube Root | `cbrt(27)` |
| `fact` | Factorial (non-negative integer) | `fact(5)` |
| `sin`, `cos`, `tan` | Trigonometry (`DEG` or `RAD` mode) | `sin(30)` |
| `log` | Base-10 Logarithm | `log(100)` |
| `ln` | Natural Logarithm | `ln(e)` |
| `abs` | Absolute Value | `abs(-42)` |
| `pi`, `e` | Mathematical Constants | `2 * pi`, `e ** 2` |

## API Routes

| Method | Route | Description |
|---|---|---|
| `GET` | `/` | Renders the main calculator web interface (`templates/index.html`). |
| `POST` | `/api/calculate` | Evaluates JSON `{"expression": "...", "angle_mode": "DEG"}` and returns result, `ans`, and updated history. |
| `GET` | `/api/history` | Returns the current calculation history and `ans` value as JSON. |
| `POST` | `/api/clear` | Clears `calc_history.txt` and resets `ans` memory to `None`. |

## Project Structure

```text
smart-scientific-calculator/
│
├── app.py                   # Flask web server entry point and JSON API routes
├── smart_calculator.py      # Core math engine, recursive-descent parser, and history module
├── requirements.txt         # Python dependencies (Flask)
├── screenshot/
│   └── calculator.png       # Web application UI screenshot
├── templates/
│   └── index.html           # Main HTML5 template with Font Awesome icons & Help modal
├── static/
│   ├── favicon.svg          # Custom dark-mode SVG calculator favicon
│   ├── css/
│   │   └── style.css        # Responsive dark-mode styling
│   └── js/
│       └── script.js        # Keypad logic, keyboard shortcuts, and Fetch API calls
├── tests/
│   └── test_calculator.py   # Unit and Flask API test suite
├── calc_history.txt         # Generated at runtime to store calculation history
├── README.md                # Project documentation
├── LICENSE                  # MIT License
└── .gitignore               # Git ignored files
```

## Installation and Setup

```bash
git clone https://github.com/rrrsahil/smart-scientific-calculator.git
cd smart-scientific-calculator

python -m venv env
# Windows:
env\Scripts\activate
# macOS / Linux:
source env/bin/activate

pip install -r requirements.txt
python app.py
```

Open your browser and navigate to `http://127.0.0.1:5000`.

## Running Tests

```bash
python -m unittest discover -s tests -v
```

## How to Use

1. Enter an expression in the CLI input bar (e.g., `(10 + 5) * 2`, `sqrt(16) + fact(4)`, `sin 30`, `ans * 2`) and press **Enter** or click **Run / Calculate**.
2. Use **DEG / RAD** in the header or keypad to switch angle units for `sin`, `cos`, and `tan`.
3. Press **Up / Down Arrow** in the input bar to recall previous expressions.
4. Click any entry in **Calculation History** to load its expression (or **Shift + Click** to insert its result).
5. Use the download button to export `calc_history.txt`, or click **Clear History** to reset.

## Error Handling

Invalid inputs and mathematical errors are caught cleanly and displayed inline without crashing:

- Division or modulo by zero (`10 / 0`, `10 % 0`)
- Square root of negative numbers (`sqrt(-4)`)
- Negative or non-integer factorial inputs (`fact(2.5)`, `fact(-3)`)
- Non-positive logarithm inputs (`log(0)`, `ln(-1)`)
- Undefined tangent angles (`tan(90)` in `DEG` mode)
- Uninitialized `ans` usage before any successful calculation
- Syntax errors, mismatched parentheses, or numerical overflow

## License

This project is licensed under the [MIT License](LICENSE).

## Author

**Alok Pandit** — GitHub: [@rrrsahil](https://github.com/rrrsahil)
