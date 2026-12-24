"""Тест № 09 из ЛР № 1. Сравнение двух вариантов первого шага (таблица 6)."""

CASE = {
    "input": {
        "objective": {"kind": "quadratic_1d", "a": 2, "b": -12, "c": 1},
        "initial_interval": [0, 4],
        "stopping": {"interval_width": 0.001},
    },
    "reference": {"x_star": [3], "f_star": -17},
    "comparison": {
        "target": "both",
        "point": {"mode": "coordinates", "atol": 0.001, "rtol": 0},
        "value": {"atol": 0.001, "rtol": 0},
    },
}


inputs = CASE["input"]
coefficients = inputs["objective"]


def objective(x):
    return coefficients["a"] * x**2 + coefficients["b"] * x + coefficients["c"]


def find_minimum(a, b, eps, objective, central_first=False):
    steps = []

    while b - a > eps:
        before = [a, b]
        middle = (a + b) / 2
        left = (a + middle) / 2
        right = (middle + b) / 2
        f_left = objective(left)
        f_middle = objective(middle)
        f_right = objective(right)

        if central_first and not steps:
            a, b = left, right
        elif f_left < f_middle:
            b = middle
        elif f_right < f_middle:
            a = middle
        else:
            a, b = left, right

        steps.append({
            "before": before,
            "points": [[left], [middle], [right]],
            "values": [f_left, f_middle, f_right],
            "after": [a, b],
        })

    x = (a + b) / 2
    return {
        "x_star": [x],
        "f_star": objective(x),
        "n_iter": len(steps),
        "stopping_reason": "interval_width",
        "step_observations": steps,
    }


def expected_first_interval(interval, objective):
    left, right = interval
    middle = (left + right) / 2
    lower = (left + middle) / 2
    upper = (middle + right) / 2
    middle_value = objective(middle)
    if objective(lower) < middle_value:
        return [left, middle]
    if objective(upper) < middle_value:
        return [middle, right]
    return [lower, upper]


def within_tolerance(actual, reference, settings):
    tolerance = settings["atol"] + settings["rtol"] * abs(reference)
    return abs(actual - reference) <= tolerance


def show_checks(case, result, objective):
    reference = case["reference"]
    settings = case["comparison"]
    x = result["x_star"][0]
    value = objective(x)
    point_ok = within_tolerance(x, reference["x_star"][0], settings["point"])
    value_ok = within_tolerance(value, reference["f_star"], settings["value"])
    numerical = "Пройдена" if point_ok and value_ok else "Ошибка"

    expected = expected_first_interval(case["input"]["initial_interval"], objective)
    steps = result["step_observations"]
    if steps:
        observed = steps[0]["after"]
        interval = f"[{observed[0]:g}; {observed[1]:g}]"
        first_step = "Пройдена" if observed == expected else "Ошибка"
    else:
        interval = "Нет шага"
        first_step = "Нет данных"

    point = f"{x:.15g}".replace(".", ",")
    print(f"{interval:<17}{result['n_iter']:<14}{point:<18}{numerical:<21}{first_step}")


a, b = inputs["initial_interval"]
eps = inputs["stopping"]["interval_width"]

print("Первое сужение   Число шагов   Найденная точка   Численная проверка   Проверка шага")

normal = find_minimum(a, b, eps, objective)
show_checks(CASE, normal, objective)

central = find_minimum(a, b, eps, objective, central_first=True)
show_checks(CASE, central, objective)

