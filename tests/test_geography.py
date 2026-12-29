import pytest
from src.geography import queue


@pytest.mark.parametrize("text, expected", [
    ("Soñé con #CARACAS", "Priority"),
    ("En Maracaibo.", "Priority"),
    (r"\nViaje a Margarita", "Priority"),
    ("En la isla de Margarita", "Priority"),
    ("El show de Margarita", "Check context"),
    ("Valencia", "Check context"),
    ("Avila 38", "Check context"),
    ("@Caracas https://example.com/Maracaibo", "No visible term"),
    ("CaracasX", "No visible term"),
])
def test_queue(text, expected):
    terms = ["Caracas", "Maracaibo", "Valencia", "Margarita", "Ávila"]
    assert queue(text, terms) == expected
