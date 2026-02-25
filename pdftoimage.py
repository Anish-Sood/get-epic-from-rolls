import os
import shutil
from pdf2image import convert_from_path, pdfinfo_from_path
# from tqdm import tqdm 

def convert_pdf_to_images(pdf_path, poppler_path=r"C:\Users\anish\Downloads\Compressed\Release-24.02.0-0\poppler-24.02.0\Library\bin", output_folder="hp rolls eci/photos"):
    # print("in Conversion function")
    if os.path.exists(output_folder):
        shutil.rmtree(output_folder)
    if os.path.exists(r"hp rolls eci\interim"):
        shutil.rmtree(r"hp rolls eci\interim")
    if os.path.exists(r"hp rolls eci\voter_boxes"):
        shutil.rmtree(r"hp rolls eci\voter_boxes")
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    if not os.path.exists(r"hp rolls eci\interim"):
        os.makedirs(r"hp rolls eci\interim")
    if not os.path.exists(r"hp rolls eci\voter_boxes"):
        os.makedirs(r"hp rolls eci\voter_boxes")

    try:
        info = pdfinfo_from_path(pdf_path, poppler_path=poppler_path)
        total_pages = info["Pages"]
        # print(f"pages found: {total_pages}")
        
        chunk_size = 20 
        
        for start_page in range(1, total_pages + 1, chunk_size):
            end_page = min(start_page + chunk_size - 1, total_pages)
            # print(f"{start_page} to {end_page}")

            images = convert_from_path(
                pdf_path, 
                dpi=300, 
                poppler_path=poppler_path,
                thread_count=4,
                first_page=start_page,
                last_page=end_page
            )

            # print(f"")
            for i, image in enumerate(images):
                actual_page_num = start_page + i
                if actual_page_num in [1, 2, total_pages]:
                    continue
                image_path = os.path.join(output_folder, f"page_{actual_page_num}.png")
                image.save(image_path, "PNG")
            
            del images

        # print("Conversion done.")
    except Exception as e:
        print(f"error converting: {e}")
        


# PDF_FOLDER_PATH = r"hp rolls eci\2025-EROLLGEN-S08-20-FinalRoll-Revision1-HIN-1-WI.pdf"
POPPLER_BIN_PATH = r"C:\Users\anish\Downloads\Compressed\Release-24.02.0-0\poppler-24.02.0\Library\bin"

    
# convert_pdf_to_images(PDF_FOLDER_PATH)