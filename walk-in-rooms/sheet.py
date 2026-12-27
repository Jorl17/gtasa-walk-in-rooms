"""Put the pictures of a folder on one sheet, two in a row, to look at a place quickly. python sheet.py <folder> [start] [count]"""
import glob
import os
import sys

from PIL import Image, ImageDraw

files = sorted(f for f in glob.glob(sys.argv[1] + '/*') if f.lower().endswith(('.png', '.jpg')))
start, count = int(sys.argv[2]) if len(sys.argv) > 2 else 0, int(sys.argv[3]) if len(sys.argv) > 3 else 12
files = files[start:start + count]
sheet = Image.new('RGB', (1600, 500 * ((len(files) + 1) // 2)))
for k, f in enumerate(files):
    picture = Image.open(f).convert('RGB')
    picture.thumbnail((800, 500))
    at = (k % 2) * 800, (k // 2) * 500
    sheet.paste(picture, at)
    ImageDraw.Draw(sheet).text((at[0] + 6, at[1] + 4), os.path.basename(f), fill=(255, 255, 0))
sheet.save('out/_map/sheet.jpg', quality=88)
print(len(files), sheet.size)
