import numpy as np

def get_sorted_text_from_raw_result(result, y_thresh=20):
    if not result or not isinstance(result, list):
        return []

    #
    data = result[0] # The main dictionary is inside the list
    texts = data.get('rec_texts', [])
    polys = data.get('dt_polys', []) # These are numpy arrays of coordinates

    # 2. Combine Text and Coordinates into a List of Objects
    combined_items = []
    
    for text, poly in zip(texts, polys):
        # Poly is a numpy array [[x1,y1], [x2,y2]...]. 
        # We need the Top-Left corner (x1, y1).
        if hasattr(poly, 'tolist'):
            poly = poly.tolist()
            
        x = poly[0][0]
        y = poly[0][1]
        
        combined_items.append({'text': text, 'x': x, 'y': y})

    # 3. Step 1 of Sorting: Sort EVERYTHING by vertical position (Y)
    combined_items.sort(key=lambda item: item['y'])

    # 4. Step 2 of Sorting: Cluster into Rows (The "Z" Order)
    final_sorted_list = []
    current_row = []

    for item in combined_items:
        if not current_row:
            current_row.append(item)
            continue
        
        # Check vertical distance from the first item in the current row
        base_y = current_row[0]['y']
        
        if abs(item['y'] - base_y) < y_thresh:
            # It's on the same line (roughly), add to bucket
            current_row.append(item)
        else:
            # The line has broken (we moved to the next row)
            # A. Sort the PREVIOUS row by X (Left to Right)
            current_row.sort(key=lambda i: i['x'])
            final_sorted_list.extend(current_row)
            
            # B. Start a new row
            current_row = [item]

    # Don't forget to add the very last row!
    if current_row:
        current_row.sort(key=lambda i: i['x'])
        final_sorted_list.extend(current_row)

    return get_reading_order(final_sorted_list)

def get_reading_order(data_list, y_tolerance=30):
    """
    Sorts OCR data into human reading order (Left->Right, Top->Bottom).
    
    Args:
        data_list: List of dicts [{'text': '...', 'x': 10, 'y': 20}, ...]
        y_tolerance: Max vertical difference (pixels) to be considered the "same line".
                     For 300DPI documents, 20-40 is usually perfect.
    """
    if not data_list:
        return []

    # 1. Initial Sort: Sort purely by Y (Top to Bottom)
    # This helps us process the document linearly.
    data_list.sort(key=lambda item: item['y'])

    sorted_result = []
    current_row = []

    # 2. Loop through items to group them into Rows
    for item in data_list:
        if not current_row:
            current_row.append(item)
            continue
        
        # We compare the current item's Y against the AVERAGE Y of the current row
        # (or just the first item of the row for speed).
        # Using the first item is safer for tabular data.
        base_y = current_row[0]['y']
        
        if abs(item['y'] - base_y) <= y_tolerance:
            # It is on the same "visual line"
            current_row.append(item)
        else:
            # The line is finished.
            # A. Sort the current row Left-to-Right (X axis)
            current_row.sort(key=lambda i: i['x'])
            
            # B. Add to final result
            sorted_result.extend(current_row)
            
            # C. Start the new row
            current_row = [item]

    # 3. Flush the last row
    if current_row:
        current_row.sort(key=lambda i: i['x'])
        sorted_result.extend(current_row)

    return sorted_result