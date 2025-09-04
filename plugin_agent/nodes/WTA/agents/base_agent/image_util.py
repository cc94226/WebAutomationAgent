from PIL import Image  
import numpy as np  
import io
import base64
  
def load_image_from_screenshot(screenshot_data):  
    # Load the image from byte data using PIL  
    image = Image.open(io.BytesIO(screenshot_data))  
    return np.array(image)  

def load_image_from_base64(base64_data):  
    # Decode the base64 data to bytes  
    image_data = base64.b64decode(base64_data)  
    # Load the image from byte data using PIL  
    image = Image.open(io.BytesIO(image_data))  
    return np.array(image) 
  
def find_most_common_line(image_array, axis):  
    # Find the most common row or column based on the specified axis (0 for rows, 1 for columns)  
    if axis == 0:  
        line_count = image_array.shape[0]  
        slice_ = lambda idx: image_array[idx, :]  
    else:  
        line_count = image_array.shape[1]  
        slice_ = lambda idx: image_array[:, idx]  
  
    line_dict = {}  
  
    # Record the occurrence of each line (row or column)  
    for i in range(line_count):  
        line_bytes = slice_(i).tobytes()  
        if line_bytes in line_dict:  
            line_dict[line_bytes] += 1  
        else:  
            line_dict[line_bytes] = 1  
  
    # Find the most frequently occurring line  
    most_common_line_bytes = max(line_dict, key=line_dict.get)  
    if axis == 0:  
        most_common_line = np.frombuffer(most_common_line_bytes, dtype=image_array.dtype).reshape((1, image_array.shape[1], image_array.shape[2]))  
    else:  
        most_common_line = np.frombuffer(most_common_line_bytes, dtype=image_array.dtype).reshape((image_array.shape[0], 1, image_array.shape[2]))  
      
    return most_common_line  
  
def find_largest_repeated_section(image_array, most_common_line, axis):  
    # Find the largest continuous range of the most common line based on the specified axis (0 for rows, 1 for columns)  
    if axis == 0:  
        line_count = image_array.shape[0]  
        slice_ = lambda idx: image_array[idx, :]  
    else:  
        line_count = image_array.shape[1]  
        slice_ = lambda idx: image_array[:, idx]  
  
    start_idx = None  
    max_range = (0, 0)  
  
    for i in range(line_count):  
        if np.array_equal(slice_(i), most_common_line.squeeze()):  
            if start_idx is None:  
                start_idx = i  
        else:  
            if start_idx is not None:  
                current_range = (start_idx, i - 1)  
                if (current_range[1] - current_range[0]) > (max_range[1] - max_range[0]):  
                    max_range = current_range  
                start_idx = None  
  
    # Handle the last possible range  
    if start_idx is not None:  
        current_range = (start_idx, line_count - 1)  
        if (current_range[1] - current_range[0]) > (max_range[1] - max_range[0]):  
            max_range = current_range  
  
    return max_range  
  
def remove_repeated_section(image_array, row_range, col_range):  
    # Remove the repeated parts of rows and columns  
    image_array = np.delete(image_array, slice(row_range[0], row_range[1] + 1), axis=0)  
    image_array = np.delete(image_array, slice(col_range[0], col_range[1] + 1), axis=1)  
    return image_array  
  
def save_image_from_array(image_array, output_path):  
    # Convert the array to a PIL image and save it  
    image = Image.fromarray(image_array)  
    image.save(output_path)  

def get_image_bytes_from_array(image_array):  
    # Convert the array to a PIL image  
    image = Image.fromarray(image_array)  
    # Save it to a byte buffer  
    byte_io = io.BytesIO()  
    image.save(byte_io, format='PNG')  # Use PNG format or any other required format  
    return byte_io.getvalue()

def get_base64_image_from_array(image_array):  
    # Convert the array to a PIL image  
    image = Image.fromarray(image_array)  
    # Save it to a byte buffer  
    byte_io = io.BytesIO()  
    image.save(byte_io, format='PNG')  # Use PNG format or any other required format  
    # Encode the byte buffer to a base64 string  
    base64_image = base64.b64encode(byte_io.getvalue())
    return base64_image
  
# Example usage  
# Assume screenshot is byte data returned from page.screenshot()  
# screenshot = await page.screenshot()  
  
# Path for demonstration purposes  
output_path = './temp.png'  
  

def remove_repeated_img_section(screenshot):
    # Load the image using screenshot data  
    image_array = load_image_from_base64(screenshot)  
    
    # Find and process the most common row  
    most_common_row = find_most_common_line(image_array, axis=0)  
    row_start, row_end = find_largest_repeated_section(image_array, most_common_row, axis=0)  
    
    # Find and process the most common column  
    most_common_col = find_most_common_line(image_array, axis=1)  
    col_start, col_end = find_largest_repeated_section(image_array, most_common_col, axis=1)  
    
    # Remove the repeated sections  
    new_image_array = remove_repeated_section(image_array, (row_start, row_end), (col_start, col_end))  
    
    # Save the result  
    save_image_from_array(new_image_array, output_path)  

    # # Convert the processed image back to bytes  
    # processed_image_bytes = get_image_bytes_from_array(new_image_array) 

    processed_image_base64 = get_base64_image_from_array(new_image_array)
    
    print(f"The processed image has been saved to {output_path}")  
    print(f"The largest repeated rows from line {row_start} to {row_end} were removed")  
    print(f"The largest repeated columns from line {col_start} to {col_end} were removed")  

    return processed_image_base64