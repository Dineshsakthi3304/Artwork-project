import os
import sys
from rendering_engine import generate_artwork

def test_rendering():
    # Mock data with 15 classes and some having 25+ functions
    data = {
        "num_imports": 5,
        "classes": []
    }
    
    for i in range(15):
        num_funcs = 25 if i % 2 == 0 else 5
        data["classes"].append({
            "name": f"Class{i}",
            "num_functions": num_funcs,
            "loc": 10 + i * 5
        })
    
    print(f"Generating artwork for {len(data['classes'])} classes...")
    image = generate_artwork(data)
    
    output_path = "verification_output.png"
    image.save(output_path)
    print(f"Artwork saved to {output_path}")

if __name__ == "__main__":
    test_rendering()
