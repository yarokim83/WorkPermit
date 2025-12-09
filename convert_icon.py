from PIL import Image
import os

png_path = r"C:/Users/baewoong.kim/.gemini/antigravity/brain/f9940cd9-2d12-4ac8-b2a5-87e3957e3376/work_permit_icon_1764853334616.png"
ico_path = "icon.ico"

try:
    img = Image.open(png_path)
    img.save(ico_path, format='ICO', sizes=[(256, 256)])
    print(f"Successfully converted {png_path} to {ico_path}")
except Exception as e:
    print(f"Error converting image: {e}")
