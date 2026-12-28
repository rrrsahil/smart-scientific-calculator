"""Flask web application for the Smart Scientific Calculator."""

from flask import Flask, jsonify, render_template, request, send_from_directory

import smart_calculator

app = Flask(__name__)


@app.route("/favicon.ico")
def favicon():
    """Serve the application favicon to prevent 404 requests."""
    return send_from_directory(
        app.static_folder, "favicon.svg", mimetype="image/svg+xml"
    )


@app.route("/", methods=["GET"])
def index():
    """Render the main calculator web interface."""
    history = list(reversed(smart_calculator.get_history()))
    ans = smart_calculator.get_last_ans()
    return render_template("index.html", history=history, ans=ans)


@app.route("/api/calculate", methods=["POST"])
def api_calculate():
    """Evaluate a calculator expression and return JSON result."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or "expression" not in data:
        return (
            jsonify(
                {
                    "status": "error",
                    "error": "Missing 'expression' field in JSON request body.",
                    "ans": smart_calculator.get_last_ans(),
                }
            ),
            400,
        )

    expr = str(data.get("expression", ""))
    angle_mode = str(data.get("angle_mode", "DEG"))
    try:
        outcome = smart_calculator.evaluate_expression(expr, angle_mode=angle_mode)
        history = list(reversed(smart_calculator.get_history()))
        return (
            jsonify(
                {
                    "status": "success",
                    "expression": outcome["expression"],
                    "result": outcome["result"],
                    "record": outcome["record"],
                    "ans": outcome["ans"],
                    "angle_mode": outcome["angle_mode"],
                    "history": history,
                }
            ),
            200,
        )
    except ValueError as err:
        return (
            jsonify(
                {
                    "status": "error",
                    "error": f"Input Error: {err}",
                    "ans": smart_calculator.get_last_ans(),
                }
            ),
            400,
        )
    except ZeroDivisionError:
        return (
            jsonify(
                {
                    "status": "error",
                    "error": "Math Error: Division or modulo by zero is not allowed.",
                    "ans": smart_calculator.get_last_ans(),
                }
            ),
            400,
        )
    except OverflowError as err:
        return (
            jsonify(
                {
                    "status": "error",
                    "error": f"Math Error: {err}",
                    "ans": smart_calculator.get_last_ans(),
                }
            ),
            400,
        )
    except Exception:
        return (
            jsonify(
                {
                    "status": "error",
                    "error": "Unexpected error while evaluating expression.",
                    "ans": smart_calculator.get_last_ans(),
                }
            ),
            500,
        )


@app.route("/api/history", methods=["GET"])
def api_history():
    """Return calculation history and current ans memory."""
    history = list(reversed(smart_calculator.get_history()))
    return jsonify(
        {
            "status": "success",
            "history": history,
            "ans": smart_calculator.get_last_ans(),
        }
    )


@app.route("/api/clear", methods=["POST"])
def api_clear():
    """Clear calculation history file and reset ans memory."""
    smart_calculator.clear_history()
    return jsonify(
        {
            "status": "success",
            "history": [],
            "ans": None,
            "message": "Calculation history cleared.",
        }
    )


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
