import match_template
import columnfind
import os
import re
import paddlecode
import pdftoimage
import boxes
import clean_output
# from paddleocr import PaddleOCR
import pytesseract
import workercall
import cleaner
import save
# from paddleocr import PaddleOCR

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


# ocr_obj = PaddleOCR(lang='hi',use_textline_orientation=False,det_db_thresh=0.3, det_db_box_thresh=0.4, det_db_unclip_ratio=1.6, det_limit_side_len=960,det_limit_type='max') 
# ocr_obj2 = PaddleOCR(use_textline_orientation=False) 

# pdf_folder_path=r"hp rolls eci\Pdfs2"
pdf_folder_path=r"V:\Sujanpur New"
pdfs=[f for f in os.listdir(pdf_folder_path) if f.lower().endswith(('.pdf'))]
pdfs.sort(key=lambda f: int(re.search(r'\d+', f).group()) if re.search(r'\d+', f) else f)

for pdf in pdfs:
    pdf_path = os.path.join(pdf_folder_path, pdf) 
    # pdf_path=r"hp rolls eci\2025-EROLLGEN-S08-20-FinalRoll-Revision1-HIN-1-WI.pdf"
    pdftoimage.convert_pdf_to_images(pdf_path)
    boxes.main()

    folder_path=r"D:\Code\hindi pdf to excel\hp rolls eci\photos"
    image_files = [f for f in os.listdir(folder_path) if f.lower().endswith(('.jpg', '.jpeg','.png'))]
    image_files.sort(key=lambda f: int(re.search(r'\d+', f).group()) if re.search(r'\d+', f) else f)
    filename="hp rolls eci/test.csv"
    for image_file in image_files:
        
        # print("hello")
        image_path = os.path.join(folder_path, image_file)
        image_name = os.path.splitext(image_file)[0]
        columnfind.extract_boxes_and_save(image_path,f"hp rolls eci/interim/{image_name}")
        match_template.extract_target_boxes(image_path,f"hp rolls eci/interim/{image_name}/{image_name}_coords.json",f"hp rolls eci/voter_boxes/{image_name}", "hp rolls eci/template.json")
        # section_raw = paddlecode.call(f"hp rolls eci/voter_boxes/{image_name}/epic.jpg",ocr_obj)
        # print(section_raw)
        # section_cleaned=cleaner.clean_paddle_output(section_raw)
        # print(section_cleaned)
        epicnum = clean_output.main(f"hp rolls eci/voter_boxes/{image_name}")
        print(epicnum)
        workercall.main(epicnum)
        # comma_separated_string = ', '.join(epicnum)
        # results=workercall.main(comma_separated_string)
        # save.save_data_safely(results)
        # # print(results)
        # save.save_to_csv(results,filename)

        # for epi in epicnum:
        #     print(epi)
        #     workercall.main(epi)

  
