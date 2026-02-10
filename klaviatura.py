#!/usr/bin/env python3
# midi_keyboard.py

import rtmidi
import sys
import time
import threading
import select
import tty
import termios

class MidiKeyboard:
    def __init__(self):
        self.midiout = None
        self.port_number = 0
        self.channel = 0
        self.current_octave = 0  # 0 = базовая октава (C4 = 60)
        
        # Отображение клавиш клавиатуры в MIDI ноты (базовая октава)
        self.key_to_note = {
            'a': 60,  # C
            'w': 61,  # C#
            's': 62,  # D
            'e': 63,  # D#
            'd': 64,  # E
            'f': 65,  # F
            't': 66,  # F#
            'g': 67,  # G
            'y': 68,  # G#
            'h': 69,  # A
            'u': 70,  # A#
            'j': 71,  # B
            'k': 72,  # C (следующая октава)
        }
        
        self.active_notes = {}  # Отслеживание активных нот
        self.old_settings = None

    def initialize_midi(self):
        try:
            self.midiout = rtmidi.MidiOut()
        except Exception as e:
            print(f"Ошибка при инициализации MIDI: {e}")
            return False
        
        # Проверяем наличие MIDI-портов
        ports = self.midiout.get_ports()
        if not ports:
            print("Нет доступных MIDI-портов!")
            return False
        
        print("Доступные MIDI-порты:")
        for i, port_name in enumerate(ports):
            print(f"  {i}: {port_name}")
        
        try:
            port_choice = int(input("Выберите порт (0-{}): ".format(len(ports)-1)))
            if 0 <= port_choice < len(ports):
                self.midiout.open_port(port_choice)
                return True
            else:
                print("Неверный номер порта!")
                return False
        except ValueError:
            print("Неверный ввод!")
            return False

    def send_note_on(self, note, velocity=100):
        if not self.midiout:
            return
        message = [0x90 + self.channel, note, velocity]
        self.midiout.send_message(message)

    def send_note_off(self, note):
        if not self.midiout:
            return
        message = [0x80 + self.channel, note, 0]
        self.midiout.send_message(message)

    def send_all_notes_off(self):
        if not self.midiout:
            return
        message = [0xB0 + self.channel, 123, 0]  # All Notes Off
        self.midiout.send_message(message)
        self.active_notes.clear()

    def send_program_change(self, program):
        if not self.midiout:
            return
        message = [0xC0 + self.channel, program]
        self.midiout.send_message(message)
        print(f"Инструмент изменен на: {program}")

    def print_help(self):
        print("\n=== MIDI Клавиатура ===")
        print("Клавиши для игры:")
        print("  a w s e d f t g y h u j k - основная октава")
        print("  A W S E D F T G Y H U J K - на октаву выше")
        print("Управление:")
        print("  1-9 - выбор инструмента")
        print("  z - понизить октаву")
        print("  x - повысить октаву")
        print("  l - All Notes Off")
        print("  h - помощь")
        print("  q - выход")
        print(f"Текущая октава: {self.current_octave}")
        print("========================\n")

    def setup_terminal(self):
        self.old_settings = termios.tcgetattr(sys.stdin)
        tty.setraw(sys.stdin.fileno())

    def restore_terminal(self):
        if self.old_settings:
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.old_settings)

    def kbhit(self):
        return select.select([sys.stdin], [], [], 0) == ([sys.stdin], [], [])

    def get_char(self):
        return sys.stdin.read(1)

    def run(self):
        if not self.initialize_midi():
            return

        self.print_help()
        self.setup_terminal()

        print("Начало игры! Нажмите 'h' для помощи, 'q' для выхода.")
        
        running = True
        
        try:
            while running:
                if self.kbhit():
                    key = self.get_char()
                    
                    # Обработка управляющих символов (ESC последовательности)
                    if ord(key) == 27:  # ESC
                        # Попытка прочитать остальную часть последовательности
                        time.sleep(0.01)
                        if self.kbhit():
                            key2 = self.get_char()
                            if key2 == '[':
                                if self.kbhit():
                                    key3 = self.get_char()
                                    # Игнорируем стрелки и другие функциональные клавиши
                                    continue
                    
                    # Управление октавами
                    if key == 'z' or key == 'Z':
                        self.current_octave = max(-2, self.current_octave - 1)
                        print(f"\rОктава понижена: {self.current_octave}")
                    elif key == 'x' or key == 'X':
                        self.current_octave = min(2, self.current_octave + 1)
                        print(f"\rОктава повышена: {self.current_octave}")
                    # Обработка нот
                    elif key.lower() in self.key_to_note:
                        base_note = self.key_to_note[key.lower()]
                        note = base_note + (self.current_octave * 12)
                        
                        # Если это заглавная буква, добавляем еще одну октаву
                        if key.isupper():
                            note += 12
                        
                        if note not in self.active_notes:
                            self.send_note_on(note)
                            self.active_notes[note] = True
                            note_name = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
                            octave_num = (note - 12) // 12
                            print(f"\rНота {note} ({note_name[note % 12]}{octave_num}) вкл")
                    # Отпускание нот
                    elif key.lower() in self.key_to_note:
                        # В режиме raw терминал может отправлять отдельные события
                        pass
                    # Управление инструментами
                    elif key.isdigit() and key != '0':
                        program = (int(key) - 1) * 8  # 0, 8, 16, 24...
                        self.send_program_change(program)
                    elif key == '0':
                        self.send_program_change(0)  # Piano
                    # All Notes Off
                    elif key == 'l' or key == 'L':
                        self.send_all_notes_off()
                        print("\rВсе ноты выключены")
                    # Помощь
                    elif key == 'h' or key == 'H':
                        self.print_help()
                    # Выход
                    elif key == 'q' or key == 'Q':
                        running = False
                        print("\rВыход...")
                
                # Небольшая задержка
                time.sleep(0.01)
                
        finally:
            self.send_all_notes_off()
            self.restore_terminal()

def main():
    try:
        keyboard = MidiKeyboard()
        keyboard.run()
    except KeyboardInterrupt:
        print("\nПрограмма прервана пользователем")
    except Exception as e:
        print(f"Ошибка: {e}")

if __name__ == "__main__":
    main()
