"""Проверки симулятора на компьютере с Python 3.8 или новее."""

import io
import os
import unittest
from contextlib import redirect_stderr
from unittest.mock import patch

from robot import DEFAULT_ROUTE, main, patrol


class PatrolTests(unittest.TestCase):
    def test_default_rectangle(self):
        # Обычный запуск. Первый поворот направляет робота на восток.
        steps = patrol(DEFAULT_ROUTE)
        self.assertEqual(steps[2], ("F2", 2, 3, "восток", 5))
        self.assertEqual(steps[-1], ("R", 0, 0, "север", 10))

    def test_compose_rectangle(self):
        # Маршрут из Compose идёт в обратную сторону.
        steps = patrol("F2 L F1 L F2 L F1 L")
        self.assertEqual(steps[2], ("F1", -1, 2, "запад", 3))
        self.assertEqual(steps[-1], ("L", 0, 0, "север", 6))

    def test_open_route(self):
        # Строчные команды и лишние пробелы тоже допустимы.
        self.assertEqual(patrol(" f2   r f1 ")[-1], ("F1", 1, 2, "восток", 3))

    def test_turn_in_place(self):
        # Четыре поворота возвращают исходный курс, не меняя пробег.
        self.assertEqual(patrol("L L L L")[-1], ("L", 0, 0, "север", 0))

    def test_boundaries(self):
        # Обе допустимые границы длины одного шага включены в диапазон.
        self.assertEqual(patrol("F1 F99")[-1], ("F99", 0, 100, "север", 100))

    def test_bad_route(self):
        # Неверная команда должна приводить к ошибке ввода.
        for value in ("", " ", "F", "F0", "F100", "F-2", "F1 X"):
            with self.subTest(route=value), self.assertRaises(ValueError):
                patrol(value)

    def test_error_exit_code(self):
        # Проверяем код завершения и номер ошибочного шага в сообщении.
        with patch.dict(os.environ, {"ROBOT_ROUTE": "L F0"}):
            errors = io.StringIO()
            with redirect_stderr(errors):
                self.assertEqual(main(), 2)
            self.assertIn("шаг 2", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
