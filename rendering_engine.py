from PIL import Image, ImageDraw
import random

def generate_artwork(data):
    """
    Generates an image based on the parsed data.
    - Imports -> Clouds
    - Classes -> Buildings
    - Functions -> Windows
    """
    width, height = 800, 800
    background_color = (20, 20, 40) # Night sky
    
    image = Image.new("RGB", (width, height), background_color)
    draw = ImageDraw.Draw(image)

    # Check for Fallback Rule
    if data.get("is_fallback", False):
        return draw_character_art(image, draw, data.get("raw_source", ""))

    ground_height = 100

    # 0. Draw Stars (Background)
    for _ in range(50):
        sx = random.randint(0, width)
        sy = random.randint(0, height - ground_height - 50)
        s_size = random.randint(1, 2)
        draw.ellipse([sx, sy, sx + s_size, sy + s_size], fill=(255, 255, 200))

    # 1. Draw Ground
    draw.rectangle([0, height - ground_height, width, height], fill=(20, 20, 25))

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
            ty = random.randint(20, 80)
            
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
            y = random.randint(20, 80)

        existing_clouds.append((x, y, cloud_size))
        
        cloud_color = (255, 255, 255)
        draw.ellipse([x + cloud_size*0.2, y - cloud_size*0.2, x + cloud_size*0.8, y + cloud_size*0.4], fill=cloud_color)
        draw.ellipse([x, y + cloud_size*0.1, x + cloud_size*0.5, y + cloud_size*0.6], fill=cloud_color)
        draw.ellipse([x + cloud_size*0.5, y + cloud_size*0.1, x + cloud_size, y + cloud_size*0.6], fill=cloud_color)
        draw.rectangle([x + cloud_size*0.2, y + cloud_size*0.3, x + cloud_size*0.8, y + cloud_size*0.6], fill=cloud_color)
        draw.ellipse([x + cloud_size*0.1, y + cloud_size*0.3, x + cloud_size*0.3, y + cloud_size*0.5], fill=cloud_color)
        draw.ellipse([x + cloud_size*0.7, y + cloud_size*0.3, x + cloud_size*0.9, y + cloud_size*0.5], fill=cloud_color)

    # 3. Draw Buildings (Classes)
    classes = data.get("classes", [])
    num_buildings = len(classes)
    
    if num_buildings > 0:
        margin = 30
        available_width = width - (2 * margin)
        building_gap = 10 if num_buildings > 10 else 20
        building_width = (available_width - (max(0, num_buildings - 1) * building_gap)) // num_buildings
        
        if building_width < 10:
            building_width = 10
            building_gap = 5 if num_buildings > 20 else 10

        start_x = margin

        for i, cls in enumerate(classes):
            base_height = cls.get("loc", 10) * 8 
            variance = random.uniform(0.7, 1.3)
            building_height = max(80, min(350, base_height * variance)) 

            x1 = start_x
            y1 = height - ground_height - building_height
            x2 = x1 + building_width
            y2 = height - ground_height

            r = random.randint(40, 90)
            g = random.randint(40, 90)
            b = random.randint(60, 110)
            color = (r, g, b)
            
            # Simple Rectangle Body
            draw.rectangle([x1, y1, x2, y2], fill=color, outline=(20, 20, 20))

            # 4. Draw Windows (Functions)
            num_functions = cls.get("num_functions", 0)
            if num_functions > 0:
                win_size = 10
                win_gap = 6
                
                if num_functions > 15:
                    win_size = 7
                    win_gap = 4
                
                win_cols = max(1, (building_width - 4) // (win_size + win_gap))
                rows_needed = (num_functions + win_cols - 1) // win_cols
                
                # Check height
                total_win_height = rows_needed * (win_size + win_gap) + 10
                if total_win_height > building_height - 10:
                    building_height = min(400, total_win_height + 20)
                    y1 = height - ground_height - building_height
                    draw.rectangle([x1, y1, x2, y2], fill=color, outline=(20, 20, 20))

                current_win = 0
                win_y_start = y1 + 10
                win_x_start = x1 + 5

                for row in range(int(rows_needed)):
                    if current_win >= num_functions: break
                    for col in range(int(win_cols)):
                        if current_win >= num_functions: break
                        
                        wx = win_x_start + col * (win_size + win_gap)
                        wy = win_y_start + row * (win_size + win_gap)
                        
                        if wy + win_size > y2 - 5: break

                        draw.rectangle([wx, wy, wx + win_size, wy + win_size], fill=(255, 255, 180)) 
                        current_win += 1

            start_x += building_width + building_gap

    return image

def draw_character_art(image, draw, raw_source):
    """
    Renders artwork based on each character in the code.
    Rules:
    - Letters (a–z, A–Z) -> Circles
    - Numbers (0–9) -> Triangles
    - Operators (+, -, *, /) -> Stars
    - Brackets ((), {}, []) -> Squares
    """
    width, height = 800, 800
    x, y = 20, 20
    shape_size = 20
    gap = 10
    
    # Define star helper
    def draw_star(draw, center, size, fill):
        cx, cy = center
        n = 5
        external_radius = size / 2
        internal_radius = external_radius / 2.5
        points = []
        for i in range(2 * n):
            radius = external_radius if i % 2 == 0 else internal_radius
            angle = math.radians(i * 360 / (2 * n) - 90)
            px = cx + radius * math.cos(angle)
            py = cy + radius * math.sin(angle)
            points.append((px, py))
        draw.polygon(points, fill=fill, outline=(0, 0, 0))

    import math # Needed for star calculation

    for char in raw_source:
        fill_color = (random.randint(50, 255), random.randint(50, 255), random.randint(50, 255))
        
        if char.isalpha():
            # Letters -> Circles
            draw.ellipse([x, y, x + shape_size, y + shape_size], fill=fill_color, outline=(0, 0, 0))
        elif char.isdigit():
            # Numbers -> Triangles
            draw.polygon([(x + shape_size/2, y), (x, y + shape_size), (x + shape_size, y + shape_size)], fill=fill_color, outline=(0, 0, 0))
        elif char in "+-*/":
            # Operators -> Stars
            draw_star(draw, (x + shape_size/2, y + shape_size/2), shape_size, fill=fill_color)
        elif char in "()[]{}":
            # Brackets -> Squares
            draw.rectangle([x, y, x + shape_size, y + shape_size], fill=fill_color, outline=(0, 0, 0))
        else:
            # Skip non-mapped chars like spaces but keep the flow moving? 
            # Actually, let's just not draw but skip a space
            pass
        
        # Advance positioning
        if char not in "\r\n\t ": # Only move if we might have drawn something or it's a gap
             x += shape_size + gap
        
        if x > width - 40 or char == "\n":
            x = 20
            y += shape_size + gap
        
        if y > height - 40:
            break # Stop if we overflow the canvas

    # Save the artwork as requested
    image.save("character_art.png")
    return image
