from PIL import Image, ImageDraw
import random
import math

def generate_artwork(data):
    """
    Generates "The Code Ecosystem" artwork.
    - Classes -> Trees
    - Functions -> Branches/Leaves
    - Complexity -> Health/Color
    - Imports -> Clouds
    """
    width, height = 800, 800
    background_color = (135, 206, 235)  # Sky blue for day-time ecosystem
    
    # Adjust background based on overall complexity (health of the environment)
    overall_comp = data.get("overall_complexity", 1)
    if overall_comp > 10:
        background_color = (135, 180, 200) # Slightly gloomier
    
    image = Image.new("RGB", (width, height), background_color)
    draw = ImageDraw.Draw(image)

    # Check for Fallback Rule
    if data.get("is_fallback", False):
        import rendering_engine
        return rendering_engine.draw_character_art(image, draw, data.get("raw_source", ""))

    # 1. Draw Organic Ground
    ground_color = (34, 139, 34) # Forest green
    if overall_comp > 8:
        ground_color = (101, 67, 33) # Earthy brown if high complexity
    
    draw.rectangle([0, height - 100, width, height], fill=ground_color)

    # 2. Draw Clouds (Imports)
    num_imports = data.get("num_imports", 0)
    existing_clouds = []

    for _ in range(num_imports):
        cloud_size = random.randint(40, 70)
        
        # Try to find a non-overlapping position
        x, y = 0, 0
        found_spot = False
        
        for attempt in range(20):
            tx = random.randint(50, width - 100)
            ty = random.randint(20, 100)
            
            overlap = False
            for (ex, ey, esize) in existing_clouds:
                dist = ((tx - ex)**2 + (ty - ey)**2)**0.5
                min_dist = (cloud_size + esize) / 2 + 30
                if dist < min_dist:
                    overlap = True
                    break
            
            if not overlap:
                x, y = tx, ty
                found_spot = True
                break
        
        if not found_spot:
            x = random.randint(50, width - 100)
            y = random.randint(20, 100)

        existing_clouds.append((x, y, cloud_size))
        
        cloud_color = (255, 255, 255)
        # Fluffy Cloud Style
        draw.ellipse([x + cloud_size*0.2, y - cloud_size*0.2, x + cloud_size*0.8, y + cloud_size*0.4], fill=cloud_color)
        draw.ellipse([x, y + cloud_size*0.1, x + cloud_size*0.5, y + cloud_size*0.6], fill=cloud_color)
        draw.ellipse([x + cloud_size*0.5, y + cloud_size*0.1, x + cloud_size, y + cloud_size*0.6], fill=cloud_color)
        draw.rectangle([x + cloud_size*0.2, y + cloud_size*0.3, x + cloud_size*0.8, y + cloud_size*0.6], fill=cloud_color)
        draw.ellipse([x + cloud_size*0.1, y + cloud_size*0.3, x + cloud_size*0.3, y + cloud_size*0.5], fill=cloud_color)
        draw.ellipse([x + cloud_size*0.7, y + cloud_size*0.3, x + cloud_size*0.9, y + cloud_size*0.5], fill=cloud_color)

    # 3. Draw Trees (Classes)
    classes = data.get("classes", [])
    num_trees = len(classes)
    
    if num_trees > 0:
        spacing = width // (num_trees + 1)
        for i, cls in enumerate(classes):
            x = spacing * (i + 1)
            y = height - 100
            
            # Health color based on complexity
            complexity = cls.get("complexity", 1)
            # CC < 5: Green, CC > 15: Brown
            health_ratio = max(0, min(1, (complexity - 2) / 13))
            # Interpolate between Green (34, 139, 34) and Brown (139, 69, 19)
            r = int(34 + (139 - 34) * health_ratio)
            g = int(139 + (69 - 139) * health_ratio)
            b = int(34 + (19 - 34) * health_ratio)
            tree_color = (r, g, b)
            
            # Tree height based on LOC
            loc = cls.get("loc", 20)
            trunk_height = min(150, max(40, loc * 2))
            
            # Draw Trunk
            draw.rectangle([x - 5, y - trunk_height, x + 5, y], fill=(92, 64, 51))
            
            # Recursive branches (Functions)
            num_functions = cls.get("num_functions", 1)
            draw_branches(draw, x, y - trunk_height, trunk_height * 0.8, -90, num_functions, tree_color)

    return image

def draw_branches(draw, x, y, length, angle, depth, color):
    if depth <= 0 or length < 5:
        # Draw Leaves
        leaf_size = random.randint(3, 8)
        draw.ellipse([x - leaf_size, y - leaf_size, x + leaf_size, y + leaf_size], fill=color)
        return

    # Calculate end point
    new_x = x + math.cos(math.radians(angle)) * length
    new_y = y + math.sin(math.radians(angle)) * length
    
    # Draw branch
    width = max(1, int(length / 10))
    draw.line([x, y, new_x, new_y], fill=(92, 64, 51), width=width)
    
    # Recurse
    # Split into 2-3 branches
    num_splits = 2 if depth < 5 else 3
    for _ in range(num_splits):
        new_angle = angle + random.randint(-30, 30)
        new_length = length * random.uniform(0.6, 0.8)
        draw_branches(draw, new_x, new_y, new_length, new_angle, depth - 1, color)
