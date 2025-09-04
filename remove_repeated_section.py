from PIL import Image  
import numpy as np  
  
def load_image_as_array(image_path):  
    # 使用PIL加载图像，不转换为灰度  
    image = Image.open(image_path)  
    return np.array(image)  
  
def find_most_common_line(image_array, axis):  
    # 根据指定轴（0表示行，1表示列）查找最常出现的行或列  
    if axis == 0:  
        line_count = image_array.shape[0]  
        slice_ = lambda idx: image_array[idx, :]  
    else:  
        line_count = image_array.shape[1]  
        slice_ = lambda idx: image_array[:, idx]  
  
    line_dict = {}  
  
    # 记录每个线条（行或列）的出现次数  
    for i in range(line_count):  
        line_bytes = slice_(i).tobytes()  
        if line_bytes in line_dict:  
            line_dict[line_bytes] += 1  
        else:  
            line_dict[line_bytes] = 1  
  
    # 找到出现次数最多的线条  
    most_common_line_bytes = max(line_dict, key=line_dict.get)  
    if axis == 0:  
        most_common_line = np.frombuffer(most_common_line_bytes, dtype=image_array.dtype).reshape((1, image_array.shape[1], image_array.shape[2]))  
    else:  
        most_common_line = np.frombuffer(most_common_line_bytes, dtype=image_array.dtype).reshape((image_array.shape[0], 1, image_array.shape[2]))  
      
    return most_common_line  
  
def find_largest_repeated_section(image_array, most_common_line, axis):  
    # 根据指定轴（0表示行，1表示列）查找最常出现的线条的最大连续范围  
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
  
    # 处理最后一个可能的范围  
    if start_idx is not None:  
        current_range = (start_idx, line_count - 1)  
        if (current_range[1] - current_range[0]) > (max_range[1] - max_range[0]):  
            max_range = current_range  
  
    return max_range  
  
def remove_repeated_section(image_array, row_range, col_range):  
    # 截掉行和列的重复部分  
    image_array = np.delete(image_array, slice(row_range[0], row_range[1] + 1), axis=0)  
    image_array = np.delete(image_array, slice(col_range[0], col_range[1] + 1), axis=1)  
    return image_array  
  
def save_image_from_array(image_array, output_path):  
    # 转换为PIL图像并保存  
    image = Image.fromarray(image_array)  
    image.save(output_path)  
  
# 示例使用  
image_path = './12_agent.png'
output_path = './mini_12_agent.png'
  
image_array = load_image_as_array(image_path)  
  
# 处理最常出现的行  
most_common_row = find_most_common_line(image_array, axis=0)  
row_start, row_end = find_largest_repeated_section(image_array, most_common_row, axis=0)  
  
# 处理最常出现的列  
most_common_col = find_most_common_line(image_array, axis=1)  
col_start, col_end = find_largest_repeated_section(image_array, most_common_col, axis=1)  
  
# 删除重复部分  
new_image_array = remove_repeated_section(image_array, (row_start, row_end), (col_start, col_end))  
  
# 保存结果  
save_image_from_array(new_image_array, output_path)  
  
print(f"处理后的图像已保存到 {output_path}")  
print(f"最大重复的行从第 {row_start} 行到第 {row_end} 行被删除")  
print(f"最大重复的列从第 {col_start} 列到第 {col_end} 列被删除")  
