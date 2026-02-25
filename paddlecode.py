import cv2
import numpy as np
import matplotlib.pyplot as plt
import os
import re
# from paddleocr import PaddleOCR
import readingorder as readingorder

def test_ocr_quality(image_for_ocr, ocr_obj):
    h, w = image_for_ocr.shape[:2]

    #---------------
    # crop_limit = int(w * 0.40)
    
    # image_for_ocr = image_for_ocr[:, :crop_limit]
    # crop_pixels = 8 
    # if h > (2 * crop_pixels) and w > (2 * crop_pixels):
    #     # Slicing: [y_start : y_end, x_start : x_end]
    #     image_for_ocr = image_for_ocr[crop_pixels:h-crop_pixels, crop_pixels:w-crop_pixels]
    # #-----------------------------

    test_crop = cv2.copyMakeBorder(image_for_ocr,top=50, bottom=50, left=50, right=0, borderType=cv2.BORDER_CONSTANT, value=[255, 255, 255]) # White

    # if h < 50 or w < 50:
    #     test_crop = cv2.resize(test_crop, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)

    if len(test_crop.shape) == 2:
        test_crop_3ch = cv2.cvtColor(test_crop, cv2.COLOR_GRAY2BGR)
    else:
        test_crop_3ch = test_crop

    # testing
    # plt.figure(figsize=(5,5))
    # plt.imshow(test_crop_3ch, cmap='gray')
    # plt.title("Testing this area for OCR")
    # plt.show()
    # debug_path = "debug_ocr_input.jpg"
    # cv2.imwrite(debug_path, test_crop_3ch)
    result = ocr_obj.ocr(test_crop_3ch)

    # print("\nResult")
    
    if not result:
        print("No results returned.")
        return []

    sorted_result=readingorder.get_sorted_text_from_raw_result(result)
    text_lines = [item['text'] for item in sorted_result]
    print(text_lines)
    return text_lines

def preprocess_image(image_path):
    if not os.path.exists(image_path):
        print(f"Error: File not found at {image_path}")
        return None, None

    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    return img, gray

# def save_image_opencv(image, save_path):
#     os.makedirs(os.path.dirname(save_path), exist_ok=True)
#     cv2.imwrite(save_path, image)
#     print(f"✓ Image saved to: {save_path}")


# main
# image_file = r"oncemore\matched\allblock.jpg" # Make sure path is correct
# output_dir = r"debug_output"

def call(image_file, ocr_obj):
    original, processed_gray = preprocess_image(image_file)

    if original is not None:
        
        return test_ocr_quality(processed_gray, ocr_obj)
        
        # debug images
        # save_image_opencv(original, f"{output_dir}/01_original_cv.jpg")
        # save_image_opencv(processed_gray, f"{output_dir}/02_grayscale_for_ocr.jpg")
        # save_image_opencv(debug_binary, f"{output_dir}/03_binary_debug_only.jpg")
    else:
        return []
    


# folder_path="D:\Code\hindi pdf to excel\Test"
# image_files = [f for f in os.listdir(folder_path) if f.lower().endswith(('.jpg', '.jpeg','.png'))]
# image_files.sort(key=lambda f: int(re.search(r'\d+', f).group()) if re.search(r'\d+', f) else f)

# for image_file in image_files:
#     image_path = os.path.join(folder_path, image_file)
#     print()