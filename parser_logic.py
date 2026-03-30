import ast
import re
from radon.complexity import cc_visit

def parse_python(source_code):
    """Parses Python code using AST and Radon."""
    try:
        tree = ast.parse(source_code)
        complexity_results = cc_visit(source_code)
        complexity_map = {item.name: item.complexity for item in complexity_results}
    except Exception: # Catch SyntaxError or other parsing errors
        return {
            "num_imports": 0,
            "num_classes": 0,
            "num_functions": 0,
            "details": {"imports": [], "classes": [], "functions": []},
            "classes": [],
            "overall_complexity": 1,
            "raw_source": source_code,
            "is_fallback": True
        }

    data = {
        "num_imports": 0,
        "num_classes": 0,
        "num_functions": 0,
        "details": {
            "imports": [],
            "classes": [],
            "functions": []
        },
        "standalone_functions": [],
        "global_variables": 0,
        "classes": [],
        "num_loops": 0,
        "num_conditionals": 0,
        "overall_complexity": sum(complexity_map.values()) / len(complexity_map) if complexity_map else 1,
        "raw_source": source_code,
        "is_fallback": False
    }

    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            data["standalone_functions"].append({
                "name": node.name,
                "loc": node.end_lineno - node.lineno + 1,
                "complexity": complexity_map.get(node.name, 1)
            })
            data["details"]["functions"].append(node.name)
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            data["global_variables"] += 1

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for n in node.names:
                data["num_imports"] += 1
                data["details"]["imports"].append(n.name)
        elif isinstance(node, ast.ImportFrom):
            data["num_imports"] += 1
            data["details"]["imports"].append(node.module or "relative")
        elif isinstance(node, (ast.For, ast.While)):
            data["num_loops"] += 1
        elif isinstance(node, ast.If):
            data["num_conditionals"] += 1
        elif isinstance(node, ast.ClassDef):
            data["num_classes"] += 1
            data["details"]["classes"].append(node.name)
            class_info = {
                "name": node.name,
                "num_functions": 0,
                "loc": node.end_lineno - node.lineno + 1,
                "complexity": complexity_map.get(node.name, 1)
            }
            for item in node.body:
                if isinstance(item, ast.FunctionDef):
                    class_info["num_functions"] += 1
            data["classes"].append(class_info)
        elif isinstance(node, ast.FunctionDef) and not any(isinstance(n, ast.ClassDef) for n in ast.walk(node)):
             # We already handled standalone functions, but let's count all functions for details if not in class
             # (Actually the loop above handles standalone. Let's just count all for 'functions' list)
             pass

    # Total function count for analytics
    all_funcs = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]
    data["num_functions"] = len(all_funcs)
    # Filter out functions that are already in standalone_functions to avoid duplicates in details
    standalone_names = [f["name"] for f in data["standalone_functions"]]
    for f in all_funcs:
        if f.name not in standalone_names:
            data["details"]["functions"].append(f.name)

    # Aggregate occurrences
    from collections import Counter
    class_name_counts = Counter(data["details"]["classes"])
    data["details"]["classes"] = [f"{k} = {v}" if v > 1 else k for k, v in class_name_counts.items()]
    
    func_name_counts = Counter(data["details"]["functions"])
    data["details"]["functions"] = [f"{k} = {v}" if v > 1 else k for k, v in func_name_counts.items()]
    
    # Python logic elements aggregation (manual type gathering)
    # Re-finding types for aggregation labels
    logic_types = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.For, ast.While)): logic_types.append(type(node).__name__.lower())
        elif isinstance(node, ast.If): logic_types.append("if")
    
    logic_counts = Counter(logic_types)
    data["logic_labels"] = [f"{k} = {v}" for k, v in logic_counts.items()]

    # Record actual counts before fallback logic
    data["metrics"] = {
        "num_imports": data["num_imports"],
        "num_classes": data["num_classes"],
        "num_functions": data["num_functions"],
        "num_loops": data["num_loops"],
        "num_conditionals": data["num_conditionals"],
        "overall_complexity": data["overall_complexity"]
    }

    return data

def parse_c(source_code):
    """Parses C code for custom mapping: include, function -> cloud, variable -> building, loop, control -> window."""
    # 1. Detect Includes and Functions (Clouds)
    includes = re.findall(r'#include\s*[<"]([^>"]+)[>"]', source_code)
    # Heuristic for C function definitions: type name(params) {
    function_matches = re.findall(r'\b(\w+)\s+(\w+)\s*\([^)]*\)\s*\{', source_code)
    functions = [m[1] for m in function_matches]
    
    # 2. Detect Variables (Buildings)
    # Heuristic for variable declarations/definitions: type name = ...; or type name;
    variable_matches = re.findall(r'\b(?:int|float|double|char|long|short|void|bool|unsigned|signed|struct|enum|union)\s+(\w+)', source_code)
    # Filter out functions and common keywords
    variables = [v for v in variable_matches if v not in functions and v not in ['main']]
    
    # 3. Detect Loops and Control Statements (Windows)
    loops = re.findall(r'\b(for|while|do)\b', source_code)
    controls = re.findall(r'\b(if|else|switch|case|default|break|continue|return|goto)\b', source_code)
    
    # 4. Aggregate occurrences (New shared logic)
    from collections import Counter
    var_counts = Counter(variables)
    loop_counts = Counter(loops)
    control_counts = Counter(controls)

    formatted_variables = [f"{k} = {v}" if v > 1 else k for k, v in var_counts.items()]
    # User's logic control example: "if = 3, else = 3, switch = 1"
    # This implies they want the count for ALL used logic elements.
    logic_counts = Counter(loops + controls)
    formatted_logic = [f"{k} = {v}" for k, v in logic_counts.items()]

    # 5. Map to shared structure
    data = {
        "num_imports": len(includes) + len(functions),
        "num_classes": len(variables),
        "num_functions": len(loops) + len(controls),
        "num_loops": len(loops),
        "num_conditionals": len(controls),
        "details": {
            "imports": includes + functions,
            "classes": formatted_variables,
            "functions": formatted_logic
        },
        "classes": [],
        "overall_complexity": 1 + (len(loops) * 0.5) + (len(controls) * 0.2),
        "raw_source": source_code,
        "is_fallback": (len(includes) + len(functions) + len(variables) + len(loops) + len(controls)) == 0
    }
    
    data["logic_labels"] = data["details"]["functions"]
    
    data["metrics"] = {
        "num_imports": data["num_imports"],
        "num_classes": data["num_classes"],
        "num_functions": data["num_functions"],
        "num_loops": data["num_loops"],
        "num_conditionals": data["num_conditionals"],
        "overall_complexity": data["overall_complexity"]
    }

    return data

def parse_java(source_code):
    """Parses Java code: class -> cloud, method -> building, loop/conditional -> window."""
    # 1. Detect Classes (Clouds)
    classes = re.findall(r'(?:\b|^)class\s+(\w+)', source_code)
    
    # 2. Detect Methods (Buildings)
    # Simplified heuristic for Java methods
    method_matches = re.findall(r'(?:public|protected|private|static|\s|\{)[\w<>\[\]\s]+\s+(\w+)\s*\([^\)]*\)\s*(?:throws\s+[\w\s,]+)?\s*\{', source_code)
    # Filter out common keywords
    methods = [m for m in method_matches if m not in ['if', 'while', 'for', 'switch', 'return', 'catch', 'synchronized', 'new', 'else', 'try', 'finally', 'throw']]
    
    # 3. Detect Loops and Control Statements (Windows)
    loops = re.findall(r'\b(for|while|do)\b', source_code)
    controls = re.findall(r'\b(if|else|switch|case|default|break|continue|return|throw|catch|finally)\b', source_code)
    
    # 4. Map to shared structure based on user request:
    data = {
        "num_imports": len(classes),
        "num_classes": len(methods),
        "num_functions": len(loops) + len(controls),
        "num_loops": len(loops),
        "num_conditionals": len(controls),
        "details": {
            "imports": classes,
            "classes": methods,
            "functions": list(set(loops)) + list(set(controls))
        },
        "classes": [],
        "overall_complexity": 1 + (len(loops) * 0.6) + (len(controls) * 0.3),
        "raw_source": source_code,
        "is_fallback": (len(classes) + len(methods) + len(loops) + len(controls)) == 0
    }
    
    # Aggregate occurrences for Java
    from collections import Counter
    class_counts = Counter(classes)
    data["details"]["imports"] = [f"{k} = {v}" if v > 1 else k for k, v in class_counts.items()]
    
    method_counts = Counter(methods)
    data["details"]["classes"] = [f"{k} = {v}" if v > 1 else k for k, v in method_counts.items()]
    
    logic_counts = Counter(loops + controls)
    data["details"]["functions"] = [f"{k} = {v}" for k, v in logic_counts.items()]
    data["logic_labels"] = data["details"]["functions"]
    
    data["metrics"] = {
        "num_imports": data["num_imports"],
        "num_classes": data["num_classes"],
        "num_functions": data["num_functions"],
        "num_loops": data["num_loops"],
        "num_conditionals": data["num_conditionals"],
        "overall_complexity": data["overall_complexity"]
    }

    return data

def parse_code(source_code, language="python", art_style="Vector Semantic City"):
    """Unified entry point for parsing differently complex code with hierarchy fallbacks."""
    if language.lower() == "c":
        data = parse_c(source_code)
    elif language.lower() == "java":
        data = parse_java(source_code)
    else:
        data = parse_python(source_code)
        
    import re
    
    # 1. Gather all possible metrics
    metrics_obj = data.get("metrics", {})
    imports = metrics_obj.get("num_imports", 0)
    classes = metrics_obj.get("num_classes", 0)
    functions = metrics_obj.get("num_functions", 0)
    
    # Case 2 Elements (Logics)
    prints = len(re.findall(r'\bprint[sf]?\s*\(', source_code))
    ifs = len(re.findall(r'\bif\b', source_code))
    elses_whiles = len(re.findall(r'\b(?:else|elif|while)\b', source_code))
    
    # Define Slots with Priorities
    # Default City Icons
    icons = {"clouds": "☁️", "buildings": "🏢", "windows": "🪟"}
    labels = {"clouds": "Imports", "buildings": "Classes", "windows": "Functions"}
    
    # Ecosystem Overrides
    if art_style == "The Code Ecosystem":
        icons = {"clouds": "☁️", "buildings": "🌳", "windows": "🍃"}
        labels = {"clouds": "Imports", "buildings": "Classes (Trees)", "windows": "Functions (Leaves)"}

    # C Language Overrides
    if language.lower() == "c":
        labels["clouds"] = "Includes & Functions"
        labels["buildings"] = "Variables"
        labels["windows"] = "Loops & Control"
        if art_style == "The Code Ecosystem":
            labels["buildings"] = "Variables (Trees)"
            labels["windows"] = "Logic (Leaves)"

    # Java Language Overrides
    if language.lower() == "java":
        labels["clouds"] = "Classes"
        labels["buildings"] = "Methods"
        labels["windows"] = "Loops & Control"
        if art_style == "The Code Ecosystem":
            labels["buildings"] = "Methods (Trees)"
            labels["windows"] = "Logic (Leaves)"

    slots = {
        "clouds": {"label": labels["clouds"], "count": imports, "icon": icons["clouds"], "type": "imports"},
        "buildings": {"label": labels["buildings"], "count": classes, "icon": icons["buildings"], "type": "classes"},
        "windows": {"label": labels["windows"], "count": functions, "icon": icons["windows"], "type": "functions"}
    }
    
    # C/Java-Specific Type Overrides for Legend Sub-labels
    if language.lower() == "c":
        slots["clouds"]["type"] = "Header & Functions"
        slots["buildings"]["type"] = "Variable Declarations"
        slots["windows"]["type"] = "Logic Flow"
    elif language.lower() == "java":
        slots["clouds"]["type"] = "Class Definitions"
        slots["buildings"]["type"] = "Member Methods"
        slots["windows"]["type"] = "Logic Flow"
    
    # Hierarchy Fallbacks
    if slots["clouds"]["count"] == 0 and prints > 0:
        label = "Print Statements"
        slots["clouds"] = {"label": label, "count": prints, "icon": icons["clouds"], "type": "prints"}
        
    if slots["buildings"]["count"] == 0 and ifs > 0:
        label = "If Statements"
        if language.lower() == "java":
            # Map Ifs to Windows for Java as requested (Logic -> Windows)
            slots["windows"] = {"label": label, "count": ifs + slots["windows"]["count"], "icon": icons["windows"], "type": "ifs"}
        else:
            if art_style == "The Code Ecosystem":
                label = "Logic (Trees)"
            slots["buildings"] = {"label": label, "count": ifs, "icon": icons["buildings"], "type": "ifs"}
        
    if slots["windows"]["count"] == 0 and elses_whiles > 0:
        label = "Else & While"
        if art_style == "The Code Ecosystem":
            label = "Logic (Leaves)"
        slots["windows"] = {"label": label, "count": elses_whiles, "icon": icons["windows"], "type": "logics"}

    # Attach slots to data for the API
    data["visual_slots"] = slots
    
    # Sync slots back to metrics for frontend consistency
    if "metrics" not in data:
        data["metrics"] = {}
    
    data["metrics"]["num_imports"] = slots["clouds"]["count"]
    data["metrics"]["num_classes"] = slots["buildings"]["count"]
    data["metrics"]["num_functions"] = slots["windows"]["count"]
    data["metrics"]["num_loops"] = data.get("num_loops", 0)
    data["metrics"]["num_conditionals"] = data.get("num_conditionals", 0)
    data["metrics"]["overall_complexity"] = data.get("overall_complexity", 1)

    # Determine Artwork Case
    dynamic_elements_count = sum(s["count"] for s in slots.values())
    
    if dynamic_elements_count > 0:
        data["artwork_case"] = 1 # We use Case 1 rendering logic for all dynamic mappings
        data["is_fallback"] = False
        
        # Prepare for rendering engines
        data["num_imports"] = slots["clouds"]["count"]
        data["num_classes"] = slots["buildings"]["count"]
        
        # Rendering engine expects data["classes"] list for buildings/trees & windows/leaves
        if slots["buildings"]["count"] > 0:
            data["classes"] = []
            for i in range(slots["buildings"]["count"]):
                data["classes"].append({
                    "name": f"{slots['buildings']['label']}_{i}",
                    "num_functions": 0,
                    "loc": 40,
                    "complexity": 1
                })
            # Distribute "windows" count into classes
            if slots["windows"]["count"] > 0:
                for i in range(slots["windows"]["count"]):
                    data["classes"][i % slots["buildings"]["count"]]["num_functions"] += 1
        elif slots["windows"]["count"] > 0:
            # If no buildings but have windows, create one virtual container
            data["classes"] = [{
                "name": slots["windows"]["label"],
                "num_functions": slots["windows"]["count"],
                "loc": slots["windows"]["count"] * 10 + 20,
                "complexity": 1
            }]
            data["num_classes"] = 1
    else:
        # Case 3: Simple Character Code
        data["artwork_case"] = 3
        data["is_fallback"] = True
        
        # Count elements for case 3 metrics
        letters = len(re.findall(r'[a-zA-Z]', source_code))
        numbers = len(re.findall(r'[0-9]', source_code))
        operators = len(re.findall(r'[\+\-\*/]', source_code))
        brackets = len(re.findall(r'[\(\)\[\]\{\}]', source_code))
        
        data["case3_metrics"] = {
            "letters": letters,
            "numbers": numbers,
            "operators": operators,
            "brackets": brackets
        }

    data["visual_slots"] = slots
    return data
