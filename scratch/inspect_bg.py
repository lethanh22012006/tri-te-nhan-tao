import os
from PIL import Image
from collections import Counter

def inspect_folder(folder_path, log_file):
    log_file.write(f"\n=== Inspecting {folder_path} ===\n")
    if not os.path.exists(folder_path):
        log_file.write("Directory does not exist.\n")
        return
        
    for file in os.listdir(folder_path):
        if file.lower().endswith(('.png', '.jpg', '.jpeg')):
            path = os.path.join(folder_path, file)
            try:
                with Image.open(path) as img:
                    img = img.convert("RGBA")
                    w, h = img.size
                    # Get corner pixels
                    corners = [
                        img.getpixel((0, 0)),
                        img.getpixel((w - 1, 0)),
                        img.getpixel((0, h - 1)),
                        img.getpixel((w - 1, h - 1))
                    ]
                    # Find most common color in corners
                    most_common = Counter(c[:3] for c in corners).most_common(1)[0][0]
                    log_file.write(f"File: {file} | Size: {w}x{h} | Common Corner RGB: {most_common}\n")
            except Exception as e:
                log_file.write(f"Error {file}: {e}\n")

with open("scratch/inspect_results.txt", "w", encoding="utf-8") as f:
    inspect_folder("assets/Trang_bi", f)
    inspect_folder("anh/anh giao dien", f)
print("Inspection complete. Saved to scratch/inspect_results.txt")
