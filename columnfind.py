import cv2
import numpy as np
import json
import os

def sort_contours(cnts, method="left-to-right"):
    reverse = False
    i = 0
    if method == "right-to-left" or method == "bottom-to-top":
        reverse = True
    if method == "top-to-bottom" or method == "bottom-to-top":
        i = 1
    
    boundingBoxes = [cv2.boundingRect(c) for c in cnts]
    (cnts, boundingBoxes) = zip(*sorted(zip(cnts, boundingBoxes),
        key=lambda b: b[1][i], reverse=reverse))
    
    return (cnts, boundingBoxes)

def extract_boxes_and_save(image_path, output_dir):
    # print("anish")
    img = cv2.imread(image_path)
    # height, width = img.shape[:2]
    # crop_height = int(height*0.75)
    # img = img[0:crop_height, 0:width]
    # os.makedirs(output_dir, exist_ok=True)

    if img is None:
        print(f"Error: Could not read image {image_path}")
        return

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    base_name = os.path.splitext(os.path.basename(image_path))[0]

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Simple binary thresholding or Otsu's binarization
    thresh, img_bin = cv2.threshold(gray, 128, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
    
    # Invert the image (so lines are white on black background)
    img_bin = 255 - img_bin

    # 3. Define Kernels for Morphological Operations
    # The length depends on image resolution. ~1/100th of width is a good starting point.
    kernel_len = np.array(img).shape[1] // 100
    
    # Detect Vertical Lines
    ver_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, kernel_len))
    image_1 = cv2.erode(img_bin, ver_kernel, iterations=3)
    vertical_lines = cv2.dilate(image_1, ver_kernel, iterations=3)

    # Detect Horizontal Lines
    hor_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (kernel_len, 1))
    image_2 = cv2.erode(img_bin, hor_kernel, iterations=3)
    horizontal_lines = cv2.dilate(image_2, hor_kernel, iterations=3)

    # 4. Combine Lines to find the Grid
    # Weighting parameters: alpha=0.5, beta=0.5, gamma=0.0
    img_vh = cv2.addWeighted(vertical_lines, 0.5, horizontal_lines, 0.5, 0.0)
    
    # Erode and Dilate to fill gaps at intersections
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
    img_vh = cv2.erode(~img_vh, kernel, iterations=2)
    thresh, img_vh = cv2.threshold(img_vh, 128, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
    
    # Invert again to get white grid on black background for contour detection
    bit_xor = cv2.bitwise_xor(img, img, mask=img_vh) # Masking
    invert_grid = 255 - img_vh

    # 5. Find Contours (The Boxes)
    contours, hierarchy = cv2.findContours(invert_grid, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

    # Sort contours from top to bottom
    contours, boundingBoxes = sort_contours(contours, method="top-to-bottom")

    coordinates_list = []
    
    # Copy image for drawing
    vis_img = img.copy()

    # 6. Loop through contours and filter
    for i, c in enumerate(contours):
        x, y, w, h = cv2.boundingRect(c)
        
        # Filter: Ignore very small noise or the massive box wrapping the whole image
        # Adjust these values based on your image resolution
        if w < 20 or h < 20:
            continue
        if w > (img.shape[1] - 10) and h > (img.shape[0] - 10): 
            continue

        # Draw rectangle (Green, thickness 2)
        cv2.rectangle(vis_img, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.rectangle(vis_img, (56,0), (840, 113), (0, 255, 0), 2)
        
        # Add label ID for debugging
        cv2.putText(vis_img, str(i), (x, y+20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)

        # if i==4 or i==36 or i==38 or i==55:
        coordinates_list.append({
            "id": 100000,
            "x": 56,
            "y": 0,
            "width": 784,
            "height": 113,
            "crop_box": [56, 56, 840, 113] # [x_min, y_min, x_max, y_max]
        })
        coordinates_list.append({
            "id": i,
            "x": x,
            "y": y,
            "width": w,
            "height": h,
            "crop_box": [x, y, x+w, y+h] # [x_min, y_min, x_max, y_max]
        })
    


    # save image
    vis_path = os.path.join(output_dir, f"{base_name}_boxed.jpg")
    cv2.imwrite(vis_path, vis_img)
    
    # save to JSON
    json_path = os.path.join(output_dir, f"{base_name}_coords.json")
    with open(json_path, 'w') as f:
        json.dump(coordinates_list, f, indent=4)


# extract_boxes_and_save("ukrolls\photos\page_1.png", "ukrolls\interim")