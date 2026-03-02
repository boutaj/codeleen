import os

from config import MAX_CHARS 

def get_file_content(working_directory, file_path):
    working_dir_abs = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(working_dir_abs, file_path))
    valid_dir  = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs

    if not valid_dir:
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    
    if not os.path.isfile(target_dir):
        return f'Error: File not found or is not a regular file: "{file_path}"'
    
    try:
        with open(target_dir, "r") as f:
            content = f.read(MAX_CHARS)
            if f.read(1):
                content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
    except FileNotFoundError:
        return f'Error: The file {file_path} was not found.'
    except IOError:
        return f'Error: An error occurred while reading the file {file_path}.'
     
    return content