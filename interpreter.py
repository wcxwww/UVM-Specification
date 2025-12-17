#!/usr/bin/env python3
# interpreter.py
# Этап 2: Интерпретатор и операции с памятью
# Этап 3: Реализация АЛУ (sqrt)

import argparse
import json
from uvm import UVM

class Interpreter:
    def __init__(self):
        # Пункт 2.3: Разделенная память команд и данных
        self.uvm = UVM()
    
    def run(self, intermediate_file, output_dump=None, 
            memory_range=None, dump_format='json'):
        """Запуск интерпретатора - пункт 2.1"""
        
        # Загружаем программу
        print(f"Loading program from: {intermediate_file}")
        self.uvm.load_program(intermediate_file)
        
        # Выполняем программу
        print("Starting program execution...")
        self.uvm.run()
        print("Program execution completed.")
        
        # Получаем дамп регистров
        reg_dump = self.uvm.get_registers_dump()
        print("\n" + "="*50)
        print("Registers Dump")
        print("="*50)
        for i, value in enumerate(reg_dump['registers']):
            print(f"R{i:2}: {value:10}")
        print(f"PC:     {reg_dump['pc']}")
        print(f"Halted: {reg_dump['halted']}")
        
        # Определяем диапазон дампа памяти
        if memory_range:
            try:
                start, end = map(int, memory_range.split('-'))
            except:
                print(f"Invalid memory range format: {memory_range}")
                start, end = 0, 100
        else:
            start, end = 0, 100
        
        # Пункт 2.2: Получаем дамп памяти в JSON-формате
        memory_dump = self.uvm.get_memory_dump(start, end, dump_format)
        
        # Пункт 2.1: Сохраняем или выводим дамп памяти
        if output_dump:
            with open(output_dump, 'w', encoding='utf-8') as f:
                f.write(memory_dump)
            print(f"\nMemory dump saved to: {output_dump}")
            
            # Также показываем краткую информацию о дампе
            if dump_format == 'json':
                dump_data = json.loads(memory_dump)
                non_zero = dump_data['metadata']['non_zero_cells']
                print(f"Non-zero memory cells in dump: {non_zero}")
        else:
            print(f"\n" + "="*50)
            print(f"Memory Dump ({start}-{end-1})")
            print("="*50)
            
            # Для JSON показываем только ненулевые значения
            if dump_format == 'json':
                dump_data = json.loads(memory_dump)
                memory_dict = dump_data['memory']
                
                if memory_dict:
                    for addr_str, value in sorted(memory_dict.items(), 
                                                 key=lambda x: int(x[0])):
                        addr = int(addr_str)
                        if start <= addr < end:
                            print(f"  [{addr:04X}]: {value}")
                else:
                    print("  (All memory cells are zero in this range)")
            else:
                print(memory_dump)
    
    def test_array_copy(self):
        """Пункт 2.6: Тестовая программа - копирование массива"""
        print("\n" + "="*60)
        print("Testing array copy operation (Этап 2.6)")
        print("="*60)
        
        # Создаем тестовую программу вручную
        test_program = [
            # Инициализация массива [1, 2, 3, 4, 5] по адресу 100
            {'command': 'CONST', 'args': [0, 1]},
            {'command': 'STORE', 'args': [0, 100]},
            {'command': 'CONST', 'args': [0, 2]},
            {'command': 'STORE', 'args': [0, 101]},
            {'command': 'CONST', 'args': [0, 3]},
            {'command': 'STORE', 'args': [0, 102]},
            {'command': 'CONST', 'args': [0, 4]},
            {'command': 'STORE', 'args': [0, 103]},
            {'command': 'CONST', 'args': [0, 5]},
            {'command': 'STORE', 'args': [0, 104]},
            
            # Устанавливаем указатели
            {'command': 'CONST', 'args': [1, 100]},  # src pointer
            {'command': 'CONST', 'args': [2, 200]},  # dst pointer
            {'command': 'CONST', 'args': [3, 5]},    # counter
            
            # Копируем элемент 0
            {'command': 'LOAD', 'args': [0, 1, 0]},   # load from src
            {'command': 'STORE', 'args': [0, 200]},   # store to dst
            
            # Копируем элемент 1
            {'command': 'LOAD', 'args': [0, 1, 1]},
            {'command': 'STORE', 'args': [0, 201]},
            
            # Копируем элемент 2
            {'command': 'LOAD', 'args': [0, 1, 2]},
            {'command': 'STORE', 'args': [0, 202]},
            
            # Копируем элемент 3
            {'command': 'LOAD', 'args': [0, 1, 3]},
            {'command': 'STORE', 'args': [0, 203]},
            
            # Копируем элемент 4
            {'command': 'LOAD', 'args': [0, 1, 4]},
            {'command': 'STORE', 'args': [0, 204]},
        ]
        
        # Сохраняем тестовую программу
        with open('test_array_copy.json', 'w') as f:
            json.dump(test_program, f, indent=2)
        
        print("Test program created: test_array_copy.json")
        
        # Загружаем и выполняем
        self.uvm.program = test_program
        self.uvm.registers = [0] * 8
        self.uvm.data_memory = [0] * 65536
        self.uvm.run()
        
        # Проверяем результат
        original = self.uvm.data_memory[100:105]
        copied = self.uvm.data_memory[200:205]
        
        print(f"\nOriginal array at 100-104: {original}")
        print(f"Copied array at 200-204:   {copied}")
        
        if original == copied:
            print("✅ Array copy test: PASSED - Arrays match exactly")
            return True
        else:
            print("❌ Array copy test: FAILED - Arrays don't match")
            return False
    
    def test_sqrt_program(self):
        """Пункт 3.2: Тестовая программа для команды sqrt()"""
        print("\n" + "="*60)
        print("Testing SQRT program (Этап 3.2)")
        print("="*60)
        
        # Создаем тестовую программу для sqrt
        test_program = [
            # Загружаем тестовые значения в разные регистры
            {'command': 'CONST', 'args': [0, 16]},   # sqrt(16) = 4
            {'command': 'CONST', 'args': [1, 25]},   # sqrt(25) = 5
            {'command': 'CONST', 'args': [2, 100]},  # sqrt(100) = 10
            {'command': 'CONST', 'args': [3, 1]},    # sqrt(1) = 1
            {'command': 'CONST', 'args': [4, 0]},    # sqrt(0) = 0
            
            # Вычисляем sqrt для каждого значения
            # SQRT src_reg, dest_reg, offset
            {'command': 'SQRT', 'args': [0, 5, 100]},  # результат в память[R5+100]
            {'command': 'SQRT', 'args': [1, 5, 101]},  # результат в память[R5+101]
            {'command': 'SQRT', 'args': [2, 5, 102]},  # результат в память[R5+102]
            {'command': 'SQRT', 'args': [3, 5, 103]},  # результат в память[R5+103]
            {'command': 'SQRT', 'args': [4, 5, 104]},  # результат в память[R5+104]
        ]
        
        # Сохраняем тестовую программу
        with open('test_sqrt_program.json', 'w') as f:
            json.dump(test_program, f, indent=2)
        
        print("Test program created: test_sqrt_program.json")
        
        # Загружаем и выполняем
        self.uvm.program = test_program
        self.uvm.registers = [0] * 8
        self.uvm.data_memory = [0] * 65536
        self.uvm.run()
        
        # Проверяем результаты
        # R5 = 0 (не инициализирован), поэтому адреса: 100, 101, 102, 103, 104
        results = self.uvm.data_memory[100:105]
        expected = [4, 5, 10, 1, 0]
        
        print(f"\nSQRT Results from memory[100-104]: {results}")
        print(f"Expected results:                    {expected}")
        
        all_correct = True
        for i, (res, exp) in enumerate(zip(results, expected)):
            if res == exp:
                print(f"✅ Test {i}: sqrt({self.uvm.registers[i]}) = {res} (correct)")
            else:
                print(f"❌ Test {i}: sqrt({self.uvm.registers[i]}) = {res} (expected {exp})")
                all_correct = False
        
        if all_correct:
            print("\n✅ All SQRT tests PASSED")
            return True
        else:
            print("\n❌ Some SQRT tests FAILED")
            return False

# Пункт 2.1: CLI-приложение интерпретатора
def main():
    parser = argparse.ArgumentParser(
        description='Interpreter for UVM variant 14 (Этапы 2-3)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  python interpreter.py program.json
  python interpreter.py program.json --dump memory.json --range 0-100
  python interpreter.py program.json --test-array-copy
  python interpreter.py program.json --test-sqrt
        """
    )
    
    # Основные аргументы
    parser.add_argument('intermediate', 
                       help='Путь к файлу с промежуточным представлением (JSON)')
    parser.add_argument('--dump', 
                       help='Путь к файлу, куда будет сохранен дамп памяти')
    parser.add_argument('--range', default='0-100',
                       help='Диапазон адресов памяти для вывода дампа (формат: start-end)')
    parser.add_argument('--format', choices=['json', 'xml', 'csv'], 
                       default='json', help='Формат дампа памяти (по умолчанию: json)')
    
    # Тестовые аргументы
    parser.add_argument('--test-array-copy', action='store_true',
                       help='Запустить тест копирования массива (Этап 2.6)')
    parser.add_argument('--test-sqrt', action='store_true',
                       help='Запустить тест команды sqrt (Этап 3.2)')
    
    args = parser.parse_args()
    
    interpreter = Interpreter()
    
    # Запускаем тесты или основную программу
    if args.test_array_copy:
        interpreter.test_array_copy()
    elif args.test_sqrt:
        interpreter.test_sqrt_program()
    else:
        interpreter.run(args.intermediate, args.dump, args.range, args.format)

if __name__ == '__main__':
    main()