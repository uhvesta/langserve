# import.rst 5.2 regular packages: names bound in __init__ are package attributes
import shapes
from shapes import Circle, unit

Circle(2.0).area().is_integer()
unit.area() + 1
shapes.Circle(1.0).radius.upper()  # ERROR float has no upper
