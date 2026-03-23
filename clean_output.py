import re
import os
import paddlecode
import pytesseract
def main(folder_path):
    image_files = [f for f in os.listdir(folder_path) if f.lower().endswith(('.jpg', '.jpeg','.png'))]
    # Use 0 or float('inf') as a fallback to ensure we only compare integers
    image_files.sort(key=lambda f: int(re.search(r'\d+', f).group()) if re.search(r'\d+', f) else 0)
    alltext=[]
    for image_file in image_files:
        image_path = os.path.join(folder_path, image_file)
        image_name = os.path.splitext(image_file)[0]
        if image_name=="epic":
            continue
        # paddlecode.call(image_path,ocr_obj)
        text = pytesseract.image_to_string(
        image_path,
        config="--psm 6 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/"
        )
        alltext.append(text.strip())
    return alltext