import os
from PIL import Image

def main():
    base_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "anh")
    print("=== IMAGE INSPECTOR ===")
    project_root = os.path.dirname(os.path.abspath(__file__))
    for root, dirs, files in os.walk(base_dir):
        for file in files:
            if file.endswith('.png'):
                path = os.path.join(root, file)
                try:
                    with Image.open(path) as img:
                        rel = os.path.relpath(path, project_root)
                        print(f"{rel}: size={img.size}, format={img.format}, mode={img.mode}")
                except Exception as e:
                    print(f"Error reading {file}: {e}")

if __name__ == "__main__":
    main()
