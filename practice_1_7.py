"""Практические задания 1-7: строки и словари."""


def task_1():
    text = "  Привет, Python!  "
    clean = text.strip()
    print(clean)
    print(clean.upper())
    print(clean.lower())


def task_2():
    word = "программа"
    print(word[0])
    print(word[-1])
    print(word[:3])
    print(word[::-1])


def task_3():
    parts = "Иванов Иван Иванович".split()
    for part in parts:
        print(part)
    print(" | ".join(parts))


def task_4():
    prices = {"яблоко": 80, "груша": 120}
    prices["слива"] = 150
    prices["яблоко"] = 90
    del prices["груша"]
    print(prices)
    print(len(prices))


def task_5():
    student = {"name": "Аня", "group": "ИВТ-21"}
    print(student["name"])
    print(student.get("age", "не указан"))
    print("group" in student)


def task_6():
    scores = {"Аня": 85, "Борис": 54, "Вера": 91}
    for name, score in scores.items():
        if score >= 60:
            print(f"{name} — {score}")


def task_7():
    counts = {}
    for city in "москва казань москва".split():
        counts[city] = counts.get(city, 0) + 1
    for city, count in counts.items():
        print(city, count)


if __name__ == "__main__":
    tasks = (task_1, task_2, task_3, task_4, task_5, task_6, task_7)
    for number, task in enumerate(tasks, start=1):
        print(f"--- Задание {number} ---")
        task()
