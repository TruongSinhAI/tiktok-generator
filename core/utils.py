import os
import re
import unicodedata


def vietnamese_to_safe_name(text: str, max_length: int = 100) -> str:
    """
    Convert Vietnamese text to safe directory/file name
    
    Args:
        text: Vietnamese text to convert
        max_length: Maximum length of the result
        
    Returns:
        Safe string that can be used as directory/file name
    """
    # Remove HTML tags if any
    text = re.sub('<[^<]+?>', '', text)
    
    # Vietnamese character mapping
    vietnamese_map = {
        'à': 'a', 'á': 'a', 'ạ': 'a', 'ả': 'a', 'ã': 'a',
        'â': 'a', 'ầ': 'a', 'ấ': 'a', 'ậ': 'a', 'ẩ': 'a', 'ẫ': 'a',
        'ă': 'a', 'ằ': 'a', 'ắ': 'a', 'ặ': 'a', 'ẳ': 'a', 'ẵ': 'a',
        'è': 'e', 'é': 'e', 'ẹ': 'e', 'ẻ': 'e', 'ẽ': 'e',
        'ê': 'e', 'ề': 'e', 'ế': 'e', 'ệ': 'e', 'ể': 'e', 'ễ': 'e',
        'ì': 'i', 'í': 'i', 'ị': 'i', 'ỉ': 'i', 'ĩ': 'i',
        'ò': 'o', 'ó': 'o', 'ọ': 'o', 'ỏ': 'o', 'õ': 'o',
        'ô': 'o', 'ồ': 'o', 'ố': 'o', 'ộ': 'o', 'ổ': 'o', 'ỗ': 'o',
        'ơ': 'o', 'ờ': 'o', 'ớ': 'o', 'ợ': 'o', 'ở': 'o', 'ỡ': 'o',
        'ù': 'u', 'ú': 'u', 'ụ': 'u', 'ủ': 'u', 'ũ': 'u',
        'ư': 'u', 'ừ': 'u', 'ứ': 'u', 'ự': 'u', 'ử': 'u', 'ữ': 'u',
        'ỳ': 'y', 'ý': 'y', 'ỵ': 'y', 'ỷ': 'y', 'ỹ': 'y',
        'đ': 'd',
        'À': 'A', 'Á': 'A', 'Ạ': 'A', 'Ả': 'A', 'Ã': 'A',
        'Â': 'A', 'Ầ': 'A', 'Ấ': 'A', 'Ậ': 'A', 'Ẩ': 'A', 'Ẫ': 'A',
        'Ă': 'A', 'Ằ': 'A', 'Ắ': 'A', 'Ặ': 'A', 'Ẳ': 'A', 'Ẵ': 'A',
        'È': 'E', 'É': 'E', 'Ẹ': 'E', 'Ẻ': 'E', 'Ẽ': 'E',
        'Ê': 'E', 'Ề': 'E', 'Ế': 'E', 'Ệ': 'E', 'Ể': 'E', 'Ễ': 'E',
        'Ì': 'I', 'Í': 'I', 'Ị': 'I', 'Ỉ': 'I', 'Ĩ': 'I',
        'Ò': 'O', 'Ó': 'O', 'Ọ': 'O', 'Ỏ': 'O', 'Õ': 'O',
        'Ô': 'O', 'Ồ': 'O', 'Ố': 'O', 'Ộ': 'O', 'Ổ': 'O', 'Ỗ': 'O',
        'Ơ': 'O', 'Ờ': 'O', 'Ớ': 'O', 'Ợ': 'O', 'Ở': 'O', 'Ỡ': 'O',
        'Ù': 'U', 'Ú': 'U', 'Ụ': 'U', 'Ủ': 'U', 'Ũ': 'U',
        'Ư': 'U', 'Ừ': 'U', 'Ứ': 'U', 'Ự': 'U', 'Ử': 'U', 'Ữ': 'U',
        'Ỳ': 'Y', 'Ý': 'Y', 'Ỵ': 'Y', 'Ỷ': 'Y', 'Ỹ': 'Y',
        'Đ': 'D'
    }
    
    # Replace Vietnamese characters
    result = ""
    for char in text:
        if char in vietnamese_map:
            result += vietnamese_map[char]
        else:
            result += char
    
    # Remove special characters and replace with space
    result = re.sub(r'[^\w\s-]', ' ', result)
    
    # Replace multiple spaces with single space
    result = re.sub(r'\s+', ' ', result)
    
    # Replace spaces with camelCase
    words = result.strip().split()
    if not words:
        return "DefaultName"
    
    # First word lowercase, rest title case
    camel_case = words[0].lower()
    for word in words[1:]:
        if word:
            camel_case += word.capitalize()
    
    # Remove any remaining non-alphanumeric characters
    camel_case = re.sub(r'[^a-zA-Z0-9]', '', camel_case)
    
    # Ensure it starts with a letter
    if not camel_case or not camel_case[0].isalpha():
        camel_case = "news" + camel_case
    
    # Truncate to max length
    if len(camel_case) > max_length:
        camel_case = camel_case[:max_length]
    
    return camel_case


def ensure_same_drive_temp(target_path: str) -> str:
    """
    Create a temporary file on the same drive as the target path
    
    Args:
        target_path: The target file path where the temp file will be moved
        
    Returns:
        Path to temporary file on the same drive
    """
    import tempfile
    
    # Get the drive of the target path
    target_drive = os.path.splitdrive(target_path)[0]
    
    if target_drive:
        # Create temp file on the same drive
        temp_dir = os.path.join(target_drive, os.sep, "temp_tiktok")
        os.makedirs(temp_dir, exist_ok=True)
        
        # Create temporary file
        temp_fd, temp_path = tempfile.mkstemp(suffix='.wav', dir=temp_dir)
        os.close(temp_fd)  # Close the file descriptor
        return temp_path
    else:
        # Fallback to default temp
        return tempfile.mktemp(suffix='.wav')


def safe_move_file(src_path: str, dst_path: str) -> bool:
    """
    Safely move file, handling cross-drive issues
    
    Args:
        src_path: Source file path
        dst_path: Destination file path
        
    Returns:
        True if successful, False otherwise
    """
    import shutil
    
    try:
        # Ensure destination directory exists
        os.makedirs(os.path.dirname(dst_path), exist_ok=True)
        
        # Remove destination if it exists
        if os.path.exists(dst_path):
            os.remove(dst_path)
        
        # Try simple rename first (same drive)
        try:
            os.rename(src_path, dst_path)
            return True
        except OSError:
            # Cross-drive move, use copy + delete
            shutil.copy2(src_path, dst_path)
            os.remove(src_path)
            return True
            
    except Exception as e:
        print(f"Error moving file: {e}")
        return False