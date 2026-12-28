"""Unit and API tests for Smart Scientific Calculator."""

import math
import os
import unittest

import app as flask_app
import smart_calculator


class TestSmartCalculatorEngine(unittest.TestCase):
    """Test core mathematical engine, parser, memory, and history."""

    def setUp(self):
        smart_calculator.clear_history()

    def tearDown(self):
        smart_calculator.clear_history()
        if os.path.exists(smart_calculator.HISTORY_FILE):
            os.remove(smart_calculator.HISTORY_FILE)

    def test_basic_binary_operations(self):
        self.assertEqual(smart_calculator.evaluate_expression("10 + 5")["result"], 15.0)
        self.assertEqual(smart_calculator.evaluate_expression("10 - 3")["result"], 7.0)
        self.assertEqual(smart_calculator.evaluate_expression("4 * 5")["result"], 20.0)
        self.assertEqual(smart_calculator.evaluate_expression("20 / 4")["result"], 5.0)
        self.assertEqual(smart_calculator.evaluate_expression("10 // 3")["result"], 3.0)
        self.assertEqual(smart_calculator.evaluate_expression("2 ** 3")["result"], 8.0)
        self.assertEqual(smart_calculator.evaluate_expression("10 % 3")["result"], 1.0)

    def test_chained_and_nested_expressions(self):
        self.assertEqual(smart_calculator.evaluate_expression("2 + 3 * 4")["result"], 14.0)
        self.assertEqual(smart_calculator.evaluate_expression("(10 + 5) * 2")["result"], 30.0)
        self.assertEqual(smart_calculator.evaluate_expression("2 ** 3 ** 2")["result"], 512.0)
        self.assertEqual(smart_calculator.evaluate_expression("sqrt(9) + fact(4)")["result"], 27.0)
        self.assertEqual(smart_calculator.evaluate_expression("-5 + 3")["result"], -2.0)

    def test_scientific_functions_and_angle_modes(self):
        self.assertEqual(smart_calculator.evaluate_expression("sqrt(16)")["result"], 4.0)
        self.assertEqual(smart_calculator.evaluate_expression("cbrt(27)")["result"], 3.0)
        self.assertEqual(smart_calculator.evaluate_expression("cbrt(-27)")["result"], -3.0)
        self.assertEqual(smart_calculator.evaluate_expression("fact(5)")["result"], 120)
        self.assertEqual(smart_calculator.evaluate_expression("sin(30)", angle_mode="DEG")["result"], 0.5)
        self.assertEqual(smart_calculator.evaluate_expression("cos(60)", angle_mode="DEG")["result"], 0.5)
        self.assertEqual(smart_calculator.evaluate_expression("tan(45)", angle_mode="DEG")["result"], 1.0)
        self.assertAlmostEqual(
            smart_calculator.evaluate_expression("sin(pi / 2)", angle_mode="RAD")["result"], 1.0
        )
        self.assertEqual(smart_calculator.evaluate_expression("log(100)")["result"], 2.0)
        self.assertAlmostEqual(smart_calculator.evaluate_expression("ln(e)")["result"], 1.0)
        self.assertEqual(smart_calculator.evaluate_expression("abs(-42)")["result"], 42.0)

    def test_ans_memory_and_history_persistence(self):
        with self.assertRaises(ValueError):
            smart_calculator.evaluate_expression("ans * 2")

        smart_calculator.evaluate_expression("10 + 20")
        res = smart_calculator.evaluate_expression("ans * 2")
        self.assertEqual(res["result"], 60.0)
        self.assertEqual(smart_calculator.get_last_ans(), 60.0)
        self.assertEqual(len(smart_calculator.get_history()), 2)

        smart_calculator.clear_history()
        self.assertIsNone(smart_calculator.get_last_ans())
        self.assertEqual(smart_calculator.get_history(), [])

    def test_error_handling(self):
        with self.assertRaises(ZeroDivisionError):
            smart_calculator.evaluate_expression("10 / 0")
        with self.assertRaises(ValueError):
            smart_calculator.evaluate_expression("sqrt(-4)")
        with self.assertRaises(ValueError):
            smart_calculator.evaluate_expression("fact(2.5)")
        with self.assertRaises(ValueError):
            smart_calculator.evaluate_expression("log(0)")
        with self.assertRaises(ValueError):
            smart_calculator.evaluate_expression("ln(-1)")
        with self.assertRaises(ValueError):
            smart_calculator.evaluate_expression("tan(90)", angle_mode="DEG")
        with self.assertRaises(OverflowError):
            smart_calculator.evaluate_expression("10 ** 10000")
        with self.assertRaises(ValueError):
            smart_calculator.evaluate_expression("invalid_expr")


class TestFlaskAPI(unittest.TestCase):
    """Test Flask web routes and JSON API responses."""

    def setUp(self):
        self.client = flask_app.app.test_client()
        self.client.post("/api/clear")

    def tearDown(self):
        self.client.post("/api/clear")
        if os.path.exists(smart_calculator.HISTORY_FILE):
            os.remove(smart_calculator.HISTORY_FILE)

    def test_index_and_api_flow(self):
        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        self.assertIn(b"Smart Scientific Calculator", home.data)

        fav = self.client.get("/favicon.ico")
        self.assertEqual(fav.status_code, 200)
        fav.close()

        resp = self.client.post(
            "/api/calculate",
            json={"expression": "(10 + 5) * 2", "angle_mode": "DEG"},
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(data["status"], "success")
        self.assertEqual(data["result"], 30.0)
        self.assertEqual(data["ans"], 30.0)

        err_resp = self.client.post(
            "/api/calculate",
            json={"expression": "10 / 0", "angle_mode": "DEG"},
        )
        self.assertEqual(err_resp.status_code, 400)
        err_data = err_resp.get_json()
        self.assertEqual(err_data["status"], "error")
        self.assertEqual(err_data["ans"], 30.0)

        hist_resp = self.client.get("/api/history")
        self.assertEqual(hist_resp.status_code, 200)
        self.assertEqual(len(hist_resp.get_json()["history"]), 1)

        clr_resp = self.client.post("/api/clear")
        self.assertEqual(clr_resp.status_code, 200)
        self.assertIsNone(clr_resp.get_json()["ans"])
        self.assertEqual(clr_resp.get_json()["history"], [])


if __name__ == "__main__":
    unittest.main()
