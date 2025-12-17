#!/usr/bin/env python3
# assembler.py
# Этап 1: Перевод программы в промежуточное представление
# Требования 1-7 реализованы в этом файле

import yaml
import json
import struct
import sys
from spec import COMMAND_SPECS

class Assembler:
    def __init__(self):
        # Пункт 2: Поддержка всех команд спецификации
        self.command_map = {spec['name']: (code, spec) for code, spec in COMMAND_SPECS.items()}
    
    def parse_yaml(self, yaml_file):
        """Пункт 2: Парсинг YAML-файла с программой"""
        with open(yaml_file, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        return data['program']['commands']
    
    def encode_command(self, command_name, args):
        """Пункт 4: Трансляция в промежуточное представление"""
        if command_name not in self.command_map:
            raise ValueError(f"Unknown command: {command_name}")
        
        code, spec = self.command_map[command_name]
        format_spec = spec['format']
        
        # Начинаем с 0
        value = 0
        
        # Устанавливаем код операции A
        a_bits = format_spec['A']
        value |= (a_bits[2] << a_bits[0])
        
        # Устанавливаем аргументы
        if command_name == 'CONST':
            reg, const = args
            # B - константа (27 бит)
            value |= (const << format_spec['B'][0])
            # C - регистр (3 бита)
            value |= (reg << format_spec['C'][0])
            
        elif command_name == 'LOAD':
            dest_reg, src_reg, offset = args
            # B - исходный регистр
            value |= (src_reg << format_spec['B'][0])
            # C - целевой регистр
            value |= (dest_reg << format_spec['C'][0])
            # D - смещение
            value |= (offset << format_spec['D'][0])
            
        elif command_name == 'STORE':
            src_reg, mem_addr = args
            # B - регистр
            value |= (src_reg << format_spec['B'][0])
            # C - адрес памяти
            value |= (mem_addr << format_spec['C'][0])
            
        elif command_name == 'SQRT':
            src_reg, dest_reg, offset = args
            # B - смещение
            value |= (offset << format_spec['B'][0])
            # C - исходный регистр
            value |= (src_reg << format_spec['C'][0])
            # D - целевой регистр
            value |= (dest_reg << format_spec['D'][0])
        
        # Преобразуем значение в байты
        byte_size = spec['size']
        if byte_size == 1:
            return bytes([value & 0xFF])
        elif byte_size == 2:
            return struct.pack('<H', value)  # little-endian
        elif byte_size == 3:
            # 3 байта - специальная упаковка
            return bytes([
                (value >> 0) & 0xFF,
                (value >> 8) & 0xFF,
                (value >> 16) & 0xFF
            ])
        elif byte_size == 4:
            return struct.pack('<I', value)
        elif byte_size == 5:
            # 5 байт - специальная упаковка
            return bytes([
                (value >> 0) & 0xFF,
                (value >> 8) & 0xFF,
                (value >> 16) & 0xFF,
                (value >> 24) & 0xFF,
                (value >> 32) & 0xFF
            ])
        else:
            # Для больших размеров
            return value.to_bytes(byte_size, 'little')
    
    def assemble(self, yaml_file, output_bin, output_intermediate=None, test_mode=False):
        """Основная функция ассемблирования - пункт 4"""
        # Парсинг YAML
        commands = self.parse_yaml(yaml_file)
        
        intermediate = []
        binary_data = b''
        
        for i, cmd in enumerate(commands):
            command_name = cmd['command']
            args = cmd['args']
            
            # Кодируем команду
            binary = self.encode_command(command_name, args)
            
            # Пункт 4: Создаем промежуточное представление
            intermediate.append({
                'index': i,
                'command': command_name,
                'args': args,
                'binary': binary.hex(),
                'size': len(binary)
            })
            
            # Добавляем в бинарные данные
            binary_data += binary
            
            # Пункт 5: Режим тестирования с выводом полей
            if test_mode:
                print(f"Command {i}: {command_name} {args}")
                print(f"  Binary: {binary.hex()}")
                print(f"  Size: {len(binary)} bytes")
                print(f"  Fields: {self._decode_fields(binary, command_name)}")
        
        # Сохраняем бинарный файл
        with open(output_bin, 'wb') as f:
            f.write(binary_data)
        
        # Сохраняем промежуточное представление
        if output_intermediate:
            with open(output_intermediate, 'w', encoding='utf-8') as f:
                json.dump(intermediate, f, indent=2, ensure_ascii=False)
        
        # Пункт 5-6: Тестирование команд из спецификации
        if test_mode:
            self.test_spec_commands()
        
        return intermediate
    
    def _decode_fields(self, binary, command_name):
        """Пункт 5: Декодирование полей для вывода в тестовом режиме"""
        if command_name not in self.command_map:
            return {}
        
        code, spec = self.command_map[command_name]
        value = int.from_bytes(binary, 'little')
        fields = {}
        
        for field_name, (start_bit, bit_count, fixed_value) in spec['format'].items():
            mask = (1 << bit_count) - 1
            field_value = (value >> start_bit) & mask
            fields[field_name] = field_value
        
        return fields
    
    def test_spec_commands(self):
        """Пункт 6: Тестирование команд из спецификации"""
        print("\n" + "="*50)
        print("Testing spec commands (Пункт 6)")
        print("="*50)
        
        all_passed = True
        
        for code, spec in COMMAND_SPECS.items():
            print(f"\nTesting {spec['name']}:")
            
            # Кодируем тестовую команду
            if spec['name'] == 'CONST':
                binary = self.encode_command('CONST', [spec['test'][2], spec['test'][1]])
            elif spec['name'] == 'LOAD':
                binary = self.encode_command('LOAD', [spec['test'][2], spec['test'][1], spec['test'][3]])
            elif spec['name'] == 'STORE':
                binary = self.encode_command('STORE', [spec['test'][1], spec['test'][2]])
            elif spec['name'] == 'SQRT':
                binary = self.encode_command('SQRT', [spec['test'][2], spec['test'][3], spec['test'][1]])
            
            expected = bytes(spec['expected_bytes'])
            actual = binary
            
            print(f"  Expected: {expected.hex()}")
            print(f"  Actual:   {actual.hex()}")
            
            if expected == actual:
                print("  ✅ PASS: Bytes match exactly")
            else:
                print("  ❌ FAIL: Bytes don't match")
                all_passed = False
        
        print("\n" + "="*50)
        if all_passed:
            print("✅ All spec tests PASSED")
        else:
            print("❌ Some spec tests FAILED")
        print("="*50)
        
        return all_passed

# Пункт 1: CLI-приложение с аргументами командной строки
def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Assembler for UVM variant 14 (Этап 1)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  python assembler.py program.yaml program.bin
  python assembler.py program.yaml program.bin --intermediate intermediate.json --test
        """
    )
    
    # Пункт 1: Аргументы командной строки
    parser.add_argument('input', help='Путь к исходному файлу с текстом программы (YAML)')
    parser.add_argument('output', help='Путь к двоичному файлу-результату')
    parser.add_argument('--intermediate', help='Путь к файлу промежуточного представления (JSON)')
    parser.add_argument('--test', action='store_true', 
                       help='Режим тестирования (пункт 5-6)')
    
    args = parser.parse_args()
    
    assembler = Assembler()
    result = assembler.assemble(args.input, args.output, args.intermediate, args.test)
    
    if not args.test:
        print(f"\n✅ Ассемблирование завершено:")
        print(f"   Исходный файл: {args.input}")
        print(f"   Бинарный файл: {args.output}")
        if args.intermediate:
            print(f"   Промежуточное представление: {args.intermediate}")
        print(f"   Команд обработано: {len(result)}")

if __name__ == '__main__':
    main()