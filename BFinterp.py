import os

class BrFck:
    def __init__(self):
        self.memory = {}
        self.pointer = 0
        self.blocks = {}
    
    def parse(self, code):
        """Очищает код от всех символов, кроме команд Brainfuck"""
        return ''.join(c for c in code if c in '><+-.,[]')
    
    def find_blocks(self, code):
        """Находит соответствующие скобки в коде"""
        opened = []
        blocks = {}
        for i, char in enumerate(code):
            if char == '[':
                opened.append(i)
            elif char == ']':
                if not opened:
                    raise SyntaxError("Unmatched closing bracket")
                start = opened.pop()
                blocks[start] = i
                blocks[i] = start
        if opened:
            raise SyntaxError("Unmatched opening bracket")
        return blocks
    
    def run(self, code):
        """Выполняет Brainfuck код"""
        code = self.parse(code)
        self.blocks = self.find_blocks(code)
        
        self.memory = {0: 0}
        self.pointer = 0
        i = 0
        length = len(code)
        
        while i < length:
            command = code[i]
            
            if command == '>':
                self.pointer += 1
                if self.pointer not in self.memory:
                    self.memory[self.pointer] = 0
                    
            elif command == '<':
                self.pointer -= 1
                if self.pointer < 0:
                    raise MemoryError("Pointer moved below zero")
                    
            elif command == '+':
                self.memory[self.pointer] = (self.memory[self.pointer] + 1) % 256
                
            elif command == '-':
                self.memory[self.pointer] = (self.memory[self.pointer] - 1) % 256
                
            elif command == '.':
                print(chr(self.memory[self.pointer]), end='')
                
            elif command == ',':
                try:
                    user_input = input("Input: ")
                    self.memory[self.pointer] = ord(user_input[0]) if user_input else 0
                except:
                    self.memory[self.pointer] = 0
                    
            elif command == '[':
                if self.memory[self.pointer] == 0:
                    i = self.blocks[i]
                    
            elif command == ']':
                if self.memory[self.pointer] != 0:
                    i = self.blocks[i]
            
            i += 1
        print()  # Новая строка после выполнения
    
    def main(self):
        """Основной цикл интерпретатора"""
        print('BrainFuck Interpreter ver. 1.4')
        print('© Denis Krutov. All rights reserved')
        print('/run - run your code')
        print('/clear - clear current code')
        print('/exit - exit program')
        print('Enter your Brainfuck code line by line')
        print('++++++++++[>+++++++>++++++++++>+++<<<-]>++.>+.+++++++..+++.>++.<<+++++++++++++++.>.+++.------.--------.>+.')
        
        code = ''
        
        while True:
            user_input = input('& ').strip()
            
            if user_input.startswith('/'):
                command = user_input
                
                if command == '/exit':
                    #print("Goodbye!")
                    break
                    
                elif command == '/run':
                    if not code:
                        print("No code to run")
                        continue
                    try:
                        #print("Running code...")
                        self.run(code)
                    except Exception as e:
                        print(f"Error: {e}")
                    code = ''
                    
                elif command == '/clear':
                    code = ''
                    #print("Code cleared")
                    
                elif command == '/help':
                    print("Available commands:")
                    print("/run - execute current code")
                    print("/clear - clear current code")
                    print("/exit - exit program")
                    print("/help - show this help")
                    
                else:
                    print(f"Unknown command: {command}")
                    
            else:
                code += user_input
                #print(f"Code length: {len(self.parse(code))} commands")


# Запуск интерпретатора
if __name__ == "__main__":
    os.system('cls')
    interpreter = BrFck()
    interpreter.main()
