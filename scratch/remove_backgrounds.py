import os
import sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
from PIL import Image
from collections import deque, Counter

def flood_fill_remove_bg(image_path, output_path, tolerance=40):
    print(f"Processing: {image_path} -> {output_path}")
    with Image.open(image_path) as img:
        img = img.convert("RGBA")
        w, h = img.size
        pixels = img.load()
        
        # Get corner pixels to identify background color
        corners = [
            pixels[0, 0][:3],
            pixels[w - 1, 0][:3],
            pixels[0, h - 1][:3],
            pixels[w - 1, h - 1][:3]
        ]
        
        # Determine the target background color (most common corner color)
        target_bg = Counter(corners).most_common(1)[0][0]
        
        visited = [[False] * h for _ in range(w)]
        queue = deque()
        
        # Add all 4 corners to start BFS
        for x, y in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
            queue.append((x, y))
            visited[x][y] = True
            
        bg_mask = [[False] * h for _ in range(w)]
        
        # BFS
        while queue:
            cx, cy = queue.popleft()
            
            # Check color similarity with target_bg or the local corner color
            color = pixels[cx, cy][:3]
            # Euclidean color distance
            dist = sum((color[i] - target_bg[i]) ** 2 for i in range(3)) ** 0.5
            
            # Additional check: near white is also common background
            is_near_white = color[0] >= 240 and color[1] >= 240 and color[2] >= 240
            
            # For some green screen or chroma key backgrounds (like download (6).jpg)
            # which has bright green: (14, 187,  Green is dominant
            is_green_screen = (color[1] > 150 and color[1] > color[0] * 1.5 and color[1] > color[2] * 1.5)
            
            if dist <= tolerance or is_near_white or is_green_screen:
                bg_mask[cx][cy] = True
                
                # Add neighbors
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < w and 0 <= ny < h:
                        if not visited[nx][ny]:
                            visited[nx][ny] = True
                            queue.append((nx, ny))
                            
        # For any pixel marked as background, set alpha to 0
        for y in range(h):
            for x in range(w):
                if bg_mask[x][y]:
                    r, g, b, _ = pixels[x, y]
                    pixels[x, y] = (r, g, b, 0)
                    
        # Save output image
        img.save(output_path, "PNG")

def process_directories():
    # 1. Process equipment images
    trang_bi_dir = "assets/Trang_bi"
    if os.path.exists(trang_bi_dir):
        for file in os.listdir(trang_bi_dir):
            if file.lower().endswith(('.jpg', '.jpeg', '.png')):
                input_path = os.path.join(trang_bi_dir, file)
                # Keep ultimate_weapon (images.png) as png
                name, _ = os.path.splitext(file)
                output_path = os.path.join(trang_bi_dir, name + ".png")
                
                # Apply flood fill
                # We can use custom tolerances if needed (e.g. green screen might need higher/lower)
                tol = 40
                if "download (6)" in file: # Green screen gun
                    tol = 60
                
                flood_fill_remove_bg(input_path, output_path, tolerance=tol)
                
                # If input was a JPG, delete the old file
                if file.lower().endswith(('.jpg', '.jpeg')):
                    try:
                        os.remove(input_path)
                        print(f"Deleted old file: {input_path}")
                    except Exception as e:
                        print(f"Could not delete {input_path}: {e}")

    # 2. Process instructor/guide images
    giao_dien_dir = "anh/anh giao dien"
    if os.path.exists(giao_dien_dir):
        for file in os.listdir(giao_dien_dir):
            # Process files containing "người hướng dẫn"
            if "người hướng dẫn" in file.lower() and file.lower().endswith(('.jpg', '.jpeg', '.png')):
                input_path = os.path.join(giao_dien_dir, file)
                name, _ = os.path.splitext(file)
                output_path = os.path.join(giao_dien_dir, name + ".png")
                
                flood_fill_remove_bg(input_path, output_path, tolerance=40)
                
                if file.lower().endswith(('.jpg', '.jpeg')):
                    try:
                        os.remove(input_path)
                        print(f"Deleted old file: {input_path}")
                    except Exception as e:
                        print(f"Could not delete {input_path}: {e}")

if __name__ == "__main__":
    process_directories()
    print("Done removing backgrounds!")
