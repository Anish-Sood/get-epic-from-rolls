import json
import os
import cv2
import numpy as np

def calculate_iou(boxA, boxB):
    # box format: [x1, y1, x2, y2]
    xA = max(boxA[0], boxB[0])
    yA = max(boxA[1], boxB[1])
    xB = min(boxA[2], boxB[2])
    yB = min(boxA[3], boxB[3])

    interArea = max(0, xB - xA + 1) * max(0, yB - yA + 1)

    boxAArea = (boxA[2] - boxA[0] + 1) * (boxA[3] - boxA[1] + 1)
    boxBArea = (boxB[2] - boxB[0] + 1) * (boxB[3] - boxB[1] + 1)

    iou = interArea / float(boxAArea + boxBArea - interArea)
    return iou

def extract_target_boxes(image_path, detected_boxes_json, output_dir,template_json=r"D:\Code\hindi pdf to excel\oncemore\templateHP2025.json"):
    os.makedirs(output_dir, exist_ok=True)

    with open(template_json, 'r') as f:
        templates = json.load(f)

    with open(detected_boxes_json, 'r') as f:
        detected_boxes = json.load(f)
        
    img = cv2.imread(image_path)
    if img is None: return

    if not os.path.exists(output_dir): os.makedirs(output_dir)

    # print(f" processing {os.path.basename(image_path)}")

    for target in templates:
        target_name = target['name']
        target_coords = target['template_box'] 
        
        best_match = None
        highest_iou = 0.0

        for box in detected_boxes:
            detected_coords = box['crop_box'] 
            
            iou = calculate_iou(target_coords, detected_coords)
        
            if iou > 0.2 and iou > highest_iou:
                highest_iou = iou
                best_match = box
        if best_match:
            # print(f"found {target_name} -> to ID {best_match['id']}")
            
            c = best_match['crop_box']
            crop_img = img[c[1]:c[3], c[0]:c[2]] # y1:y2, x1:x2
            
            save_path = os.path.join(output_dir, f"{target_name}.jpg")
            cv2.imwrite(save_path, crop_img)
        else:
            print(f"MISSING {target_name} - No matching box found on this page.")

# extract_target_boxes(
#     image_path=r".\\input_images\page_5_300.jpg",
#     detected_boxes_json=r".\\output\page_5_300_coords.json",
#     template_json=r"oncemore\template.json","oncemore"
# )

