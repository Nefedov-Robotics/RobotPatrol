"""Движение робота по клеткам. Сторона клетки равна одному метру."""

import os
import re
import sys

# По умолчанию робот обходит прямоугольник 3 × 2 м по часовой стрелке.
DEFAULT_ROUTE = "F3 R F2 R F3 R F2 R"

# Каждому направлению соответствуют имя и смещение за один метр.
DIRECTIONS = (
    ("север", 0, 1),
    ("восток", 1, 0),
    ("юг", 0, -1),
    ("запад", -1, 0),
)


def patrol(route):
    """Вернуть журнал шагов или сообщить номер некорректной команды."""
    # Регистр и лишние пробелы не должны влиять на движение.
    commands = route.upper().split()
    if not commands:
        raise ValueError("маршрут пуст")

    # Робот начинает в начале координат и смотрит на север.
    x = y = heading = distance = 0
    steps = []
    for number, command in enumerate(commands, start=1):
        if command in ("L", "R"):
            # Поворот на месте меняет только направление на 90 градусов.
            turn = 1 if command == "R" else -1
            heading = (heading + turn) % len(DIRECTIONS)
        elif re.fullmatch(r"F[1-9][0-9]?", command):
            # Для движения от 1 до 99 м используем вектор текущего курса.
            meters = int(command[1:])
            _, dx, dy = DIRECTIONS[heading]
            x += dx * meters
            y += dy * meters
            distance += meters
        else:
            # При опечатке программа завершается с понятным сообщением.
            raise ValueError(f"шаг {number}, команда {command!r}. Нужны F1–F99, L или R")

        # Сохраняем состояние после команды для печати и автоматических тестов.
        steps.append((command, x, y, DIRECTIONS[heading][0], distance))
    return steps


def main():
    # Docker Compose может изменить маршрут без пересборки приложения.
    route = os.environ.get("ROBOT_ROUTE", DEFAULT_ROUTE)
    try:
        steps = patrol(route)
    except ValueError as error:
        print(f"Ошибка маршрута — {error}", file=sys.stderr)
        return 2

    # Печатаем весь путь. Начальная точка и итог видны на одном экране.
    print(f"RobotPatrol | UID {os.getuid()} | старт (0, 0), север")
    for number, (command, x, y, direction, distance) in enumerate(steps, start=1):
        print(f"{number:2}. {command:<3}  ({x:3}, {y:3})  {direction:<6}  {distance:3} м")

    # Возврат на базу определяем по координатам, независимо от ориентации.
    _, x, y, direction, distance = steps[-1]
    result = "на базе" if (x, y) == (0, 0) else "вне базы"
    print(f"Итог | путь {distance} м | ({x}, {y}) | {direction} | {result}")
    return 0


# При импорте из тестов симуляция не запускается.
if __name__ == "__main__":
    sys.exit(main())
