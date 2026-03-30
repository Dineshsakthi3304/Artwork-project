from parser_logic import parse_code

c_code = """
#include <stdio.h>
#include <string.h>

int main() {
    printf("Enter name: ");
    scanf("%s", name);
    printf("Enter id: ");
    scanf("%d", &id);
    printf("Thank you!");
    return 0;
}
"""

data = parse_code(c_code, language="C")

print(f"Includes Count: {data['num_imports']} (Expected 2)")
print(f"Printf Count (Buildings): {data['num_classes']} (Expected 3)")
print(f"Scanf Count (Windows): {data['num_functions']} (Expected 2)")

total_windows = sum(cls['num_functions'] for cls in data['classes'])
print(f"Total Visual Windows: {total_windows} (Expected 2)")

if data['num_imports'] == 2 and data['num_classes'] == 3 and total_windows == 2:
    print("\nSUCCESS: C Mapping is correct!")
else:
    print("\nFAILURE: Mapping mismatch.")
