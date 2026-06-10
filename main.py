from enum import Enum
import re

class Color(Enum):
    RED = "красный"
    ORANGE = "оранжевый"
    YELLOW = "желтый"
    GREEN = "зеленый"
    LIGHT_BLUE = "голубой"
    BLUE = "синий"
    PURPLE = "фиолетовый"

class PenType(Enum):
    BALL = "шариковая"
    GEL = "гелевая"

class Stationery:
    def __init__(self, price, owner_phone):
        self.price = float(price)
        self.owner_phone = str(owner_phone)

    def get_attributes(self):
        return {'price': self.price, 'phone': self.owner_phone}

    def __str__(self):
        return f"{self.__class__.__name__}(price={self.price}, phone={self.owner_phone})"

class Pencil(Stationery):
    def __init__(self, lead_hardness, color, price, owner_phone):
        super().__init__(price, owner_phone)
        self.lead_hardness = int(lead_hardness)
        self.color = Color[color.upper()] if isinstance(color, str) else color

    def get_attributes(self):
        attrs = super().get_attributes()
        attrs.update({'lead_hardness': self.lead_hardness, 'color': self.color.value})
        return attrs

    def __str__(self):
        return f"{self.__class__.__name__}(lead_hardness={self.lead_hardness}, color={self.color.value}, price={self.price}, phone={self.owner_phone})"

class Pen(Stationery):
    def __init__(self, pen_type, nib_diameter, price, owner_phone):
        super().__init__(price, owner_phone)
        self.pen_type = PenType[pen_type.upper()] if isinstance(pen_type, str) else pen_type
        self.nib_diameter = float(nib_diameter)

    def get_attributes(self):
        attrs = super().get_attributes()
        attrs.update({'type': self.pen_type.value, 'diameter': self.nib_diameter})
        return attrs

    def __str__(self):
        return f"{self.__class__.__name__}(type={self.pen_type.value}, diameter={self.nib_diameter}, price={self.price}, phone={self.owner_phone})"

class Paper(Stationery):
    def __init__(self, density, width, height, price, owner_phone):
        super().__init__(price, owner_phone)
        self.density = int(density)
        self.width = int(width)
        self.height = int(height)

    def get_attributes(self):
        attrs = super().get_attributes()
        attrs.update({'density': self.density, 'width': self.width, 'height': self.height})
        return attrs

    def __str__(self):
        return f"{self.__class__.__name__}(density={self.density}, width={self.width}, height={self.height}, price={self.price}, phone={self.owner_phone})"

class StationeryContainer:
    def __init__(self):
        self.items = []

    def add(self, item):
        self.items.append(item)

    def remove(self, condition_func):
        self.items = [item for item in self.items if not condition_func(item)]

    def print_all(self):
        if not self.items:
            print("Контейнер пуст.")
        else:
            for item in self.items:
                print(item)

class CommandProcessor:
    def __init__(self, container):
        self.container = container

    def parse_add_command(self, line):
        parts = line.split()
        obj_type = parts[1]
        params = {k: v for k, v in (part.split('=') for part in parts[2:])}
        
        if obj_type == 'Pencil':
            return Pencil(
                params.get('lead_hardness', 0), 
                params.get('color', 'RED'), 
                params.get('price', 0.0), 
                params.get('phone', '0000000000')
            )
        elif obj_type == 'Pen':
            return Pen(
                params.get('type', 'BALL'), 
                params.get('diameter', 0.5), 
                params.get('price', 0.0), 
                params.get('phone', '0000000000')
            )
        elif obj_type == 'Paper':
            return Paper(
                params.get('density', 80), 
                params.get('width', 210), 
                params.get('height', 297), 
                params.get('price', 0.0), 
                params.get('phone', '0000000000')
            )
        else:
            raise ValueError(f"Неизвестный тип объекта: {obj_type}")

    def parse_condition(self, condition_str):
        match = re.match(r'(\w+)\s*(==|!=|>|<|>=|<=)\s*(.+)', condition_str.strip())
        if not match:
            raise ValueError("Неверный формат условия")
        
        attr, op, val = match.groups()
        val = val.strip().strip("'\"")
        
        def condition_func(item):
            attrs = item.get_attributes()
            if attr not in attrs:
                return False
            item_val = attrs[attr]

            if hasattr(item_val, 'value'):
                item_val_cmp = item_val.value
            else:
                item_val_cmp = item_val

            if isinstance(item_val_cmp, (int, float)):
                try: 
                    val_cast = type(item_val_cmp)(val)
                except ValueError: 
                    return False
            else:
                val_cast = str(val)
                
            if op == '==': return item_val == val_cast
            if op == '!=': return item_val != val_cast
            if op == '>':  return item_val > val_cast
            if op == '<':  return item_val < val_cast
            if op == '>=': return item_val >= val_cast
            if op == '<=': return item_val <= val_cast
            return False
            
        return condition_func

    def process_file(self, filename):
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except FileNotFoundError:
            print(f"Файл {filename} не найден.")
            return
            
        for line in lines:
            line = line.strip()
            if not line: continue
            
            if line.startswith('ADD'):
                try:
                    item = self.parse_add_command(line)
                    self.container.add(item)
                    print(f"Успешно добавлен: {item}")
                except Exception as e:
                    print(f"Ошибка ADD: {e}")
            elif line.startswith('REM'):
                condition_str = line[3:].strip()
                try:
                    cond_func = self.parse_condition(condition_str)
                    self.container.remove(cond_func)
                    print(f"Выполнено удаление по условию: {condition_str}")
                except Exception as e:
                    print(f"Ошибка REM: {e}")
            elif line == 'PRINT':
                print("\n--- Содержимое контейнера ---")
                self.container.print_all()
                print("----------------------------\n")
            else:
                print(f"Неизвестная команда: {line}")

if __name__ == "__main__":
    container = StationeryContainer()
    processor = CommandProcessor(container)

    filename = "commands.txt"
    print(f"Начало обработки файла: {filename}\n")
    processor.process_file(filename)