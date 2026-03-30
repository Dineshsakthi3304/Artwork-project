from parser_logic import parse_code
import json

source_code = """
#include <stdio.h>
int main() {
    int Employee = 10;
    int Employee = 20;
    int count = 1;
    int count = 2;
    if (1) {}
    if (2) {}
    if (3) {}
    switch (count) {
        case 1: break;
    }
    return 0;
}
"""
language = "C"
art_style = "Vector Semantic City"

def test_lang(source, lang):
    print(f"\n--- Testing: {lang} ---")
    res = parse_code(source, language=lang)
    print("Details JSON:")
    print(json.dumps(res.get("details", {}), indent=2))
    if "logic_labels" in res:
        print("Logic Labels:", res["logic_labels"])

# Python Test
py_code = """
class Student: pass
class Student: pass
def display(): pass
def display(): pass
if True: pass
if False: pass
for i in range(10): pass
"""
test_lang(py_code, "Python")

# Java Test
java_code = """
public class Student {
    void display() {}
    void display() {}
}
public class Student {
    void hello() {}
}
"""
test_lang(java_code, "Java")
