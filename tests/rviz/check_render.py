"""Reject blank or incomplete RViz2 views on the fixed 1280 x 840 CI display."""
from PIL import Image

for name in ("model-view", "scan-view"):
    with Image.open(f"results/{name}.png") as image:
        assert image.size == (1280, 840), image.size
        rgb = image.convert("RGB")
        pixels = rgb.load()
        dark = white = orange = 0
        # Exclude the toolbars, dock, status bar and title.
        for y in range(110, 755):
            for x in range(400, 1220):
                r, g, b = pixels[x, y]
                dark += max(r, g, b) < 22
                white += min(r, g, b) > 210
                orange += r > 190 and g < 150 and b < 95
        print(f"{name}: dark={dark} white={white} scan={orange}")
        if name == "model-view" and (dark < 400 or white < 400):
            raise ValueError("Missing chassis or wheel silhouettes")
        if name == "scan-view" and (white < 40000 or orange < 500):
            raise ValueError("Map or scan overlay is missing")
