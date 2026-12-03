"""Draws app_icon.png (a purple rounded square with 'Aa' on it). Used by build_app.command."""

from PIL import Image, ImageDraw, ImageFont

SIZE = 1024
icon = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
draw = ImageDraw.Draw(icon)

# purple gradient inside a rounded square
gradient = Image.new("RGBA", (SIZE, SIZE))
g = ImageDraw.Draw(gradient)
for y in range(SIZE):
    t = y / SIZE
    g.line([(0, y), (SIZE, y)], fill=(int(140 - 60 * t), int(100 - 60 * t), int(255 - 80 * t), 255))
mask = Image.new("L", (SIZE, SIZE), 0)
ImageDraw.Draw(mask).rounded_rectangle([90, 90, SIZE - 90, SIZE - 90], radius=190, fill=255)
icon.paste(gradient, (0, 0), mask)

try:
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Georgia Bold.ttf", 440)
except OSError:
    font = ImageFont.load_default(size=440)
draw.text((SIZE / 2, SIZE / 2 - 20), "Aa", font=font, fill="white", anchor="mm")
draw.rounded_rectangle([330, 730, 694, 760], radius=15, fill=(255, 255, 255, 200))

icon.save("app_icon.png")
print("made app_icon.png")
