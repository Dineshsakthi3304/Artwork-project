from flask import Flask, request, jsonify
from flask_cors import CORS
import base64
from io import BytesIO
import traceback

# Import our existing logic
from parser_logic import parse_code
import rendering_engine
import ecosystem_engine

app = Flask(__name__)
CORS(app)  # Enable CORS for the React frontend

@app.route('/api/generate', methods=['POST'])
def generate_artwork():
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No JSON data provided"}), 400

        source_code = data.get('sourceCode')
        language = data.get('language')
        art_style = data.get('artStyle')

        if not source_code or not language or not art_style:
            return jsonify({"error": "Missing required fields (sourceCode, language, artStyle)"}), 400

        # 1. Parse Code
        parsed_data = parse_code(source_code, language=language, art_style=art_style)
        
        print(f"DEBUG: Language={language}, Style={art_style}")
        print(f"DEBUG: Is Fallback: {parsed_data.get('is_fallback')}")
        print(f"DEBUG: Structural Content: Imports={parsed_data.get('num_imports')}, Classes={parsed_data.get('num_classes')}, Functions={parsed_data.get('num_functions')}")

        if not parsed_data:
            return jsonify({"error": "Could not parse the code. Please check for syntax errors."}), 400

        # 2. Generate Artwork based on style
        if art_style == "Vector Semantic City":
            image = rendering_engine.generate_artwork(parsed_data)
        elif art_style == "The Code Ecosystem":
            image = ecosystem_engine.generate_artwork(parsed_data)
        else:
            return jsonify({"error": f"Unknown art style: {art_style}"}), 400

        # 3. Convert PIL Image to Base64 string for JSON response
        buffered = BytesIO()
        image.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")

        # 4. Prepare response metrics
        # Prepare metrics for both real-time analysis and modal legend
        metrics = parsed_data.get("metrics", {}).copy()
        metrics["artwork_case"] = parsed_data.get("artwork_case", 1)
        metrics["visual_slots"] = parsed_data.get("visual_slots", {})
        if "case3_metrics" in parsed_data:
            metrics["case3_metrics"] = parsed_data["case3_metrics"]

        response_data = {
            "metrics": metrics,
            "visual_slots": parsed_data.get("visual_slots", {}),
            "artwork_base64": f"data:image/png;base64,{img_str}",
            "details": parsed_data.get('details', {}),
            "raw_semantic_data": parsed_data # Optional: for debugging or advanced UI
        }

        return jsonify(response_data), 200

    except Exception as e:
        print("Error during generation:")
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Run Flask server without debug mode to avoid watching frontend/node_modules
    app.run(debug=False, port=5001)
