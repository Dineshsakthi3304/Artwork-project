from parser_logic import parse_code
from rendering_engine import generate_artwork

code = """
import os
import sys

class DataAnalyzer:
    # 12 functions to test window count
    def f1(self): pass
    def f2(self): pass
    def f3(self): pass
    def f4(self): pass
    def f5(self): pass
    def f6(self): pass
    def f7(self): pass
    def f8(self): pass
    def f9(self): pass
    def f10(self): pass
    def f11(self): pass
    def f12(self): pass

class Visualizer:
    def plot(self): pass
"""

print("Testing Parser...")
data = parse_code(code)
print(f"Data: {data}")

if data['num_imports'] == 2 and len(data['classes']) == 2:
    print("Parser Test Passed!")
else:
    print("Parser Test Failed!")

print("Testing Renderer...")
try:
    img = generate_artwork(data)
    img.save("test_output.png")
    print("Renderer Test Passed! Saved test_output.png")
except Exception as e:
    print(f"Renderer Test Failed: {e}")
