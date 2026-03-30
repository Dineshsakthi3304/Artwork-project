from parser_logic import parse_code

java_code = """
public class ArtworkGenerator {
    private String name;

    public void generateArt() {
        if (true) {
            for (int i = 0; i < 10; i++) {
                System.out.println("Generating...");
            }
        }
    }

    public static void main(String[] args) {
        System.out.println("Hello World");
    }
}

class SecondaryComponent {
    public void help() {
        return;
    }
}
"""

# Test Vector Semantic City Style
result = parse_code(java_code, language="Java", art_style="Vector Semantic City")

import sys
import io

# Set encoding to utf-8 for console output to handle icons
if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        # Fallback for older python versions if needed
        import codecs
        sys.stdout = codecs.getwriter("utf-8")(sys.stdout.detach())

print("--- Java Verification Results ---")
print(f"Language: Java")
print(f"Artwork Case: {result.get('artwork_case')}")

slots = result.get('visual_slots', {})
for key, slot in slots.items():
    try:
        print(f"Slot {key}: {slot['label']} | Icon: {slot['icon']} | Count: {slot['count']} | Type: {slot['type']}")
    except UnicodeEncodeError:
        print(f"Slot {key}: {slot['label']} | Count: {slot['count']} | Type: {slot['type']}")

# Expected:
# Classes -> Clouds (num_imports) -> Count 2
# Methods -> Buildings (num_classes) -> Count 3
# Loops/Conditionals -> Windows (num_functions) -> Count 3 (if, for, return)

print("\n--- Correctness Check ---")
if slots['clouds']['count'] == 2 and slots['clouds']['label'] == "Classes":
    print("[PASS] Classes mapped to Clouds correctly.")
else:
    print(f"[FAIL] Classes mapping failed. Count: {slots['clouds']['count']}, Label: {slots['clouds']['label']}")

if slots['buildings']['count'] == 3 and slots['buildings']['label'] == "Methods":
    print("[PASS] Methods mapped to Buildings correctly.")
else:
    print(f"[FAIL] Methods mapping failed. Count: {slots['buildings']['count']}, Label: {slots['buildings']['label']}")

if slots['windows']['count'] == 3 and slots['windows']['label'] == "Loops & Control":
    print("[PASS] Loops/Conditionals mapped to Windows correctly.")
else:
    print(f"[FAIL] Loops/Conditionals mapping failed. Count: {slots['windows']['count']}, Label: {slots['windows']['label']}")
