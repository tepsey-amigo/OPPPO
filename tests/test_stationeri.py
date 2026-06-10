import pytest
import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from main import (
    Color, PenType, Stationery, Pencil, Pen, Paper, 
    StationeryContainer, CommandProcessor
)

def test_stationery_base():
    item = Stationery(price=100.5, owner_phone="89001234567")
    assert item.price == 100.5
    assert item.owner_phone == "89001234567"
    assert item.get_attributes() == {'price': 100.5, 'phone': "89001234567"}
    assert "Stationery" in str(item)

def test_pencil_creation():
    pencil = Pencil(lead_hardness=2, color="RED", price=50.0, owner_phone="123")
    assert pencil.lead_hardness == 2
    assert pencil.color == Color.RED
    assert pencil.get_attributes()['color'] == "красный"

def test_pen_creation():
    pen = Pen(pen_type="GEL", nib_diameter=0.7, price=150.0, owner_phone="456")
    assert pen.pen_type == PenType.GEL
    assert pen.nib_diameter == 0.7
    assert pen.get_attributes()['type'] == "гелевая"

def test_paper_creation():
    paper = Paper(density=80, width=210, height=297, price=300.0, owner_phone="789")
    assert paper.density == 80
    assert paper.width == 210
    assert paper.height == 297

def test_pencil_invalid_color():
    with pytest.raises(KeyError):
        Pencil(lead_hardness=2, color="INVALID_COLOR", price=50.0, owner_phone="123")

def test_pen_invalid_type():
    with pytest.raises(KeyError):
        Pen(pen_type="MARKER", nib_diameter=0.7, price=150.0, owner_phone="456")

def test_invalid_price_type():
    item = Stationery(price="200.0", owner_phone="123")
    assert isinstance(item.price, float)
    assert item.price == 200.0

def test_container_add_and_remove():
    container = StationeryContainer()
    pencil = Pencil(2, "BLUE", 50.0, "111")
    pen = Pen("BALL", 0.5, 100.0, "222")
    
    container.add(pencil)
    container.add(pen)
    assert len(container.items) == 2

    container.remove(lambda x: x.price < 75.0)
    assert len(container.items) == 1
    assert container.items[0] == pen

def test_container_remove_no_match():
    container = StationeryContainer()
    container.add(Pencil(2, "RED", 50.0, "111"))
    container.remove(lambda x: x.price > 1000.0)
    assert len(container.items) == 1

def test_parse_add_command_pencil():
    container = StationeryContainer()
    processor = CommandProcessor(container)
    item = processor.parse_add_command("ADD Pencil lead_hardness=3 color=GREEN price=40 phone=999")
    assert isinstance(item, Pencil)
    assert item.lead_hardness == 3
    assert item.color == Color.GREEN

def test_parse_condition_equal():
    container = StationeryContainer()
    processor = CommandProcessor(container)
    cond_func = processor.parse_condition("price == 100.0")
    item = Pen("BALL", 0.5, 100.0, "123")
    assert cond_func(item) is True
    assert cond_func(Pen("BALL", 0.5, 200.0, "123")) is False

def test_parse_condition_color_enum():
    container = StationeryContainer()
    processor = CommandProcessor(container)
    cond_func = processor.parse_condition("color == 'красный'")
    item = Pencil(2, "RED", 50.0, "123")
    assert cond_func(item) is True

def test_parse_add_command_unknown_type():
    container = StationeryContainer()
    processor = CommandProcessor(container)
    with pytest.raises(ValueError, match="Неизвестный тип объекта"):
        processor.parse_add_command("ADD Eraser price=10")

def test_parse_condition_invalid_format():
    container = StationeryContainer()
    processor = CommandProcessor(container)
    with pytest.raises(ValueError, match="Неверный формат условия"):
        processor.parse_condition("price 100")

def test_process_file_not_found(capsys):
    container = StationeryContainer()
    processor = CommandProcessor(container)
    processor.process_file("non_existent_file.txt")
    captured = capsys.readouterr()
    assert "не найден" in captured.out

def test_process_file_valid_commands(tmp_path):
    d = tmp_path / "sub"
    d.mkdir()
    p = d / "commands.txt"
    p.write_text("ADD Pencil lead_hardness=2 color=RED price=50 phone=123\nPRINT\n", encoding="utf-8")
    
    container = StationeryContainer()
    processor = CommandProcessor(container)
    processor.process_file(str(p))
    
    assert len(container.items) == 1
    assert isinstance(container.items[0], Pencil)

def test_process_file_invalid_command(tmp_path, capsys):
    d = tmp_path / "sub"
    d.mkdir()
    p = d / "commands.txt"
    p.write_text("INVALID_COMMAND\n", encoding="utf-8")
    
    container = StationeryContainer()
    processor = CommandProcessor(container)
    processor.process_file(str(p))
    
    captured = capsys.readouterr()
    assert "Неизвестная команда" in captured.out