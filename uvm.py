# uvm.py
# Этап 2: Интерпретатор и операции с памятью
# Этап 3: Реализация АЛУ (sqrt)
import math
import json

class UVM:
    def __init__(self, memory_size=65536, register_count=8):
        """Пункт 2.3: Модель памяти УВМ с разделением памяти команд и данных"""
        # Память данных
        self.data_memory = [0] * memory_size
        
        # Память команд (хранит промежуточное представление)
        self.code_memory = []
        
        # Регистры (для варианта 14)
        self.registers = [0] * register_count
        
        # Программа (загруженные команды)
        self.program = []
        self.pc = 0  # Program Counter
        
        # Флаги
        self.halted = False
        
    def load_program(self, intermediate_file):
        """Загрузка программы из промежуточного представления"""
        with open(intermediate_file, 'r', encoding='utf-8') as f:
            self.program = json.load(f)
            self.code_memory = self.program  # Для разделения памяти
    
    def execute_command(self, command):
        """Выполнение одной команды"""
        cmd_name = command['command']
        args = command['args']
        
        # Пункт 2.5: Реализация базовых команд
        if cmd_name == 'CONST':
            # CONST dest_reg, value
            # Загрузка константы в регистр
            dest_reg, value = args
            self.registers[dest_reg] = value
            
        elif cmd_name == 'LOAD':
            # LOAD dest_reg, src_reg, offset
            # Чтение из памяти
            dest_reg, src_reg, offset = args
            mem_addr = self.registers[src_reg] + offset
            if 0 <= mem_addr < len(self.data_memory):
                self.registers[dest_reg] = self.data_memory[mem_addr]
            else:
                raise MemoryError(f"Invalid memory address: {mem_addr}")
                
        elif cmd_name == 'STORE':
            # STORE src_reg, mem_addr
            # Запись в память
            src_reg, mem_addr = args
            if 0 <= mem_addr < len(self.data_memory):
                self.data_memory[mem_addr] = self.registers[src_reg]
            else:
                raise MemoryError(f"Invalid memory address: {mem_addr}")
                
        elif cmd_name == 'SQRT':
            # SQRT src_reg, dest_reg, offset
            # Пункт 3.1: Реализация команды sqrt()
            src_reg, dest_reg, offset = args
            value = self.registers[src_reg]
            
            # Вычисляем квадратный корень
            if value >= 0:
                result = int(math.sqrt(value))
            else:
                # Для отрицательных чисел берем модуль (или можно вернуть ошибку)
                result = int(math.sqrt(-value))
            
            # Записываем в память по адресу = регистр[dest_reg] + offset
            mem_addr = self.registers[dest_reg] + offset
            if 0 <= mem_addr < len(self.data_memory):
                self.data_memory[mem_addr] = result
            else:
                raise MemoryError(f"Invalid memory address: {mem_addr}")
        
        # Увеличиваем счетчик команд
        self.pc += 1
    
    def run(self):
        """Пункт 2.4: Основной цикл интерпретатора"""
        self.pc = 0
        self.halted = False
        
        print(f"Starting execution of {len(self.program)} commands...")
        
        while not self.halted and self.pc < len(self.program):
            command = self.program[self.pc]
            try:
                self.execute_command(command)
            except Exception as e:
                print(f"❌ Error executing command {self.pc}: {command}")
                print(f"   Error: {e}")
                self.halted = True
                break
        
        if not self.halted:
            print(f"✅ Execution completed successfully")
            print(f"   Commands executed: {self.pc}")
    
    # Пункт 2.2: JSON-дампинг памяти
    def get_memory_dump(self, start_addr=0, end_addr=None, format='json'):
        """Получение дампа памяти в указанном формате"""
        if end_addr is None:
            end_addr = min(start_addr + 100, len(self.data_memory))
        
        # Обеспечиваем корректные границы
        start_addr = max(0, min(start_addr, len(self.data_memory) - 1))
        end_addr = max(start_addr + 1, min(end_addr, len(self.data_memory)))
        
        # Пункт 2.2: Формат JSON для дампа памяти
        if format.lower() == 'json':
            dump = {
                'metadata': {
                    'variant': 14,
                    'memory_size': len(self.data_memory),
                    'dump_range': f"{start_addr}-{end_addr-1}",
                    'non_zero_cells': 0
                },
                'registers': self.registers,
                'memory': {}
            }
            
            # Собираем только ненулевые ячейки для компактности
            non_zero_count = 0
            for addr in range(start_addr, end_addr):
                value = self.data_memory[addr]
                if value != 0:
                    dump['memory'][str(addr)] = value
                    non_zero_count += 1
            
            dump['metadata']['non_zero_cells'] = non_zero_count
            return json.dumps(dump, indent=2)
        
        # Также поддерживаем другие форматы для гибкости
        elif format.lower() == 'xml':
            xml = f'<memory_dump start="{start_addr}" end="{end_addr}">\n'
            for i in range(start_addr, end_addr):
                if i < len(self.data_memory):
                    xml += f'  <cell address="{i}" value="{self.data_memory[i]}"/>\n'
            xml += '</memory_dump>'
            return xml
        
        elif format.lower() == 'csv':
            csv = "address,value\n"
            for i in range(start_addr, end_addr):
                if i < len(self.data_memory):
                    csv += f"{i},{self.data_memory[i]}\n"
            return csv
        
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    def get_registers_dump(self):
        """Получение дампа регистров"""
        return {
            'registers': self.registers,
            'pc': self.pc,
            'halted': self.halted
        }
    
    def test_sqrt_operation(self):
        """Пункт 3.2: Тестовая программа для команды sqrt()"""
        print("\n" + "="*60)
        print("Testing SQRT operation (Этап 3.2)")
        print("="*60)
        
        test_cases = [
            (16, 4),   # sqrt(16) = 4
            (25, 5),   # sqrt(25) = 5
            (100, 10), # sqrt(100) = 10
            (0, 0),    # sqrt(0) = 0
            (1, 1),    # sqrt(1) = 1
        ]
        
        all_passed = True
        
        for i, (input_val, expected) in enumerate(test_cases):
            # Создаем тестовую программу
            self.registers = [0] * 8
            self.data_memory = [0] * 65536
            
            # Загружаем тестовое значение в регистр 0
            self.registers[0] = input_val
            
            # Выполняем sqrt
            self.execute_command({
                'command': 'SQRT',
                'args': [0, 1, 100]  # sqrt(R0), результат в память[R1+100]
            })
            
            # Проверяем результат
            result_addr = self.registers[1] + 100  # 0 + 100 = 100
            result = self.data_memory[result_addr]
            
            if result == expected:
                print(f"✅ Test {i+1}: sqrt({input_val}) = {result} (expected {expected})")
            else:
                print(f"❌ Test {i+1}: sqrt({input_val}) = {result} (expected {expected})")
                all_passed = False
        
        print("="*60)
        if all_passed:
            print("✅ All SQRT tests PASSED")
        else:
            print("❌ Some SQRT tests FAILED")
        print("="*60)
        
        return all_passed