from parser_logic import parse_code

c_code = """
#include <stdio.h>

int global_var = 10;

void say_hello() {
    int i;
    for (i = 0; i < 5; i++) {
        if (i % 2 == 0) {
            printf("Hello %d\\n", i);
        }
    }
}

int main() {
    say_hello();
    return 0;
}
"""

print("Testing C Language Parsing...")
# Style 1
data = parse_code(c_code, language="C", art_style="Vector Semantic City")
slots = data["visual_slots"]

print(f"\nStyle: Vector Semantic City")
print(f"Clouds (Includes & Functions): {slots['clouds']['count']} (Expected: 1 include + 3 functions = 4)")
print(f"Buildings (Variables): {slots['buildings']['count']} (Expected: global_var + i = 2)")
print(f"Windows (Loops & Control): {slots['windows']['count']} (Expected: for + if + return = 3)")

print(f"\nLabels check:")
print(f"Clouds Label: {slots['clouds']['label']}")
print(f"Buildings Label: {slots['buildings']['label']}")
print(f"Windows Label: {slots['windows']['label']}")

# Style 2
data_eco = parse_code(c_code, language="C", art_style="The Code Ecosystem")
slots_eco = data_eco["visual_slots"]

print(f"\nStyle: The Code Ecosystem")
print(f"Buildings Label: {slots_eco['buildings']['label']}")
print(f"Windows Label: {slots_eco['windows']['label']}")

# Verify Python haven't changed
python_code = "import os\ndef test(): pass"
data_py = parse_code(python_code, language="python")
slots_py = data_py["visual_slots"]
print(f"\nPython Check:")
print(f"Clouds Label: {slots_py['clouds']['label']} (Expected: Imports)")
