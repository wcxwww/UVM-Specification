#!/usr/bin/env python3
# run_tests.py
# Скрипт для запуска всех тестов из задания

import subprocess
import os
import sys

def run_command(cmd):
    """Запуск команды и вывод результата"""
    print(f"\n{'='*60}")
    print(f"Running: {cmd}")
    print(f"{'='*60}")
    
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    
    if result.stdout:
        print(result.stdout)
    
    if result.stderr:
        print("STDERR:", result.stderr)
    
    print(f"Return code: {result.returncode}")
    return result.returncode == 0

def main():
    print("="*60)
    print("Running all tests for UVM variant 14")
    print("="*60)
    
    all_passed = True
    
    # Этап 1: Тестирование ассемблера
    print("\n" + "="*60)
    print("Этап 1: Тестирование ассемблера")
    print("="*60)
    
    # Тест 1: Ассемблирование с проверкой спецификации
    if run_command("python assembler.py test.asm.yaml test.bin --intermediate test_intermediate.json --test"):
        print("✅ Этап 1.5-6: Тестирование спецификации PASSED")
    else:
        print("❌ Этап 1.5-6: Тестирование спецификации FAILED")
        all_passed = False
    
    # Проверяем создание файлов
    if os.path.exists("test.bin") and os.path.exists("test_intermediate.json"):
        print("✅ Файлы созданы: test.bin, test_intermediate.json")
    else:
        print("❌ Файлы не созданы")
        all_passed = False
    
    # Этап 2: Тестирование интерпретатора
    print("\n" + "="*60)
    print("Этап 2: Тестирование интерпретатора")
    print("="*60)
    
    # Запускаем интерпретатор с тестовой программой
    if run_command("python interpreter.py test_intermediate.json --dump memory_dump.json --range 0-250"):
        print("✅ Этап 2.1-5: Интерпретатор работает")
    else:
        print("❌ Этап 2.1-5: Интерпретатор FAILED")
        all_passed = False
    
    # Тест копирования массива
    if run_command("python interpreter.py test_intermediate.json --test-array-copy"):
        print("✅ Этап 2.6: Тест копирования массива PASSED")
    else:
        print("❌ Этап 2.6: Тест копирования массива FAILED")
        all_passed = False
    
    # Этап 3: Тестирование АЛУ (sqrt)
    print("\n" + "="*60)
    print("Этап 3: Тестирование АЛУ (sqrt)")
    print("="*60)
    
    # Тест команды sqrt
    if run_command("python interpreter.py test_intermediate.json --test-sqrt"):
        print("✅ Этап 3.1-2: Тест команды sqrt PASSED")
    else:
        print("❌ Этап 3.1-2: Тест команды sqrt FAILED")
        all_passed = False
    
    # Финальный результат
    print("\n" + "="*60)
    print("Итоговый результат:")
    print("="*60)
    
    if all_passed:
        print("✅ ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!")
        print("Все требования этапов 1-3 выполнены.")
    else:
        print("❌ НЕКОТОРЫЕ ТЕСТЫ НЕ ПРОЙДЕНЫ")
        sys.exit(1)

if __name__ == '__main__':
    main()