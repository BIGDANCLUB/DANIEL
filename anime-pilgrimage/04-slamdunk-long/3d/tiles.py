"""Cuts the ten small pictures of the opening from finished map frames of this film: python3 tiles.py <folder with f_%06d.jpg, 30 per second>"""
import os, sys
from PIL import Image
T = [87.0, 128.0, 176.0, 201.0, 233.0, 267.0, 292.0, 330.0, 355.0, 391.0]; D = os.path.dirname(os.path.abspath(__file__)) + '/private/'
for i, t in enumerate(T): im = Image.open(f'{sys.argv[1]}/f_{round(t * 30):06d}.jpg'); w, h = im.size; c = h * 344 / 318; im.crop((int((w - c) / 2), 0, int((w + c) / 2), h)).resize((688, 636), Image.LANCZOS).save(f'{D}tile_{i + 1}.jpg', quality=92)
