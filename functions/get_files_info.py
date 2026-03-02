import os
from google.genai import types

def get_files_info(working_directory, directory="."):
    working_dir_abs = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
    valid_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs

    if not valid_dir:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    if not os.path.isdir(target_dir):
        return f'Error: "{directory}" is not a directory'
    
    files = []
    try:
        with os.scandir(target_dir) as dir:
            for file in dir:
                files.append(f"- {file.name}: file_size={file.stat().st_size} bytes, is_dir={file.is_dir()}")
    except PermissionError:
        return "Error: Permission denied!"
    except FileNotFoundError:
        return "Error: Directory not found!"

    return "\n".join(files)

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)