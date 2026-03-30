from parser_logic import parse_code

source_code = """
import os

def top_func1():
    pass

class MyClass1:
    def method1(self):
        pass

class MyClass2:
    def method2(self):
        pass
"""

# Case 1: Classes exist
data = parse_code(source_code, language="Python")
num_classes = 2 # MyClass1, MyClass2
num_buildings = len(data['classes'])

print(f"Total Functions: {data['num_functions']}") # top_func1 + 2 methods = 3
print(f"Classes: {num_classes}")
print(f"Buildings: {num_buildings}")

total_windows = sum(cls['num_functions'] for cls in data['classes'])
print(f"Total Windows: {total_windows}")

if num_buildings == num_classes and total_windows == data['num_functions']:
    print("\nSUCCESS: Building count matches class count, and all windows are shown!")
else:
    print("\nFAILURE: Mismatch in counts.")

# Case 2: No classes exist (Edge case)
source_no_classes = "def only_func(): pass"
data_no_classes = parse_code(source_no_classes, language="Python")
print(f"\nNo Class Case - Buildings: {len(data_no_classes['classes'])} (Should be 1)")
