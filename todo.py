#!/usr/bin/env python3

import sys
from datetime import date
from pathlib import Path

try:
    from colorama import init, Fore, Style
    init(autoreset=True)
except ImportError:
    class Fore:
        RED = GREEN = YELLOW = RESET = ''
    class Style:
        BRIGHT = RESET_ALL = ''
    print("Установите colorama: pip install colorama", file=sys.stderr)

TASKS_FILE = "tasks.txt"

def load_tasks(filepath):
    tasks = []
    if not Path(filepath).exists():
        print(f"Файл {filepath} не найден. Будет создан новый при добавлении задач.", file=sys.stderr)
        return tasks

    with open(filepath, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            if ';' not in line:
                print(f"Пропущена строка {line_num}: нет разделителя ';'", file=sys.stderr)
                continue
            date_str, desc = line.split(';', 1)
            try:
                task_date = date.fromisoformat(date_str)
                tasks.append((task_date, desc.strip()))
            except ValueError:
                print(f"Пропущена строка {line_num}: неверный формат даты '{date_str}' (нужно ГГГГ-ММ-ДД)", file=sys.stderr)
    return tasks

def categorize_task(task_date, today):
    if task_date < today:
        return 'past'
    elif task_date == today:
        return 'today'
    else:
        return 'future'

def get_color(category):
    if category == 'past':
        return Fore.RED
    elif category == 'today':
        return Fore.GREEN
    else:
        return Fore.YELLOW

def display_tasks(tasks, today):
    if not tasks:
        print("📭 Нет задач.")
        return

    tasks.sort(key=lambda x: x[0])

    print(f"\n{'='*50}")
    print(f"Список задач на {today.isoformat()}")
    print(f"{'='*50}")

    for task_date, desc in tasks:
        cat = categorize_task(task_date, today)
        color = get_color(cat)
        status_icon = "⚠️" if cat == 'past' else "📌" if cat == 'today' else "🔮"
        print(f"{color}{status_icon} {task_date.isoformat()} : {desc}{Style.RESET_ALL}")

    print(f"{'='*50}\n")

def add_task_interactive(filepath):
    print("\n➕ Добавление новой задачи")
    while True:
        date_str = input("Дата (ГГГГ-ММ-ДД): ").strip()
        try:
            task_date = date.fromisoformat(date_str)
            break
        except ValueError:
            print("Неверный формат. Используйте ГГГГ-ММ-ДД (например 2026-12-31)")
    desc = input("Описание задачи: ").strip()
    if not desc:
        print("Описание не может быть пустым. Задача не добавлена.")
        return

    with open(filepath, 'a', encoding='utf-8') as f:
        f.write(f"{task_date.isoformat()};{desc}\n")
    print(f"✅ Задача \"{desc}\" на {task_date.isoformat()} добавлена.")

def main():
    today = date.today()
    tasks = load_tasks(TASKS_FILE)

    if len(sys.argv) > 1 and sys.argv[1] == 'add':
        add_task_interactive(TASKS_FILE)
        tasks = load_tasks(TASKS_FILE)

    display_tasks(tasks, today)

if __name__ == "__main__":
    main()