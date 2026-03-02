import os
import subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=None):
    working_dir_abs = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(working_dir_abs, file_path))
    valid_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs

    if not valid_dir:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    
    if not os.path.isfile(target_dir):
        return f'Error: "{file_path}" does not exist or is not a regular file'
    
    if file_path[-3:] != ".py":
        return f'Error: "{file_path}" is not a Python file'
    
    command = ["python3", os.path.join(working_dir_abs, file_path)]
    output = []

    if args:
        command.extend(args)

    try:
        result = subprocess.run(command, cwd=working_dir_abs, capture_output=True, text=True, timeout=30)
        if result.returncode != 0:
            output.append(f"Process exited with code {result.returncode}")
        if not result.stdout or not result.stderr == "":
            output.append("No output produced")
        if result.stdout:
            output.append(f"STDOUT: \n{result.stdout}")
        if result.stderr:
            output.append(f"STDERR: \n{result.stderr}")

    except Exception as e:
        return f"Error: executing Python file: {e}"
    
    return "\n".join(output)

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file in the working directory and returns its output",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the Python file to execute, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Optional command-line arguments to pass to the Python file",
                items=types.Schema(
                    type=types.Type.STRING,
                    description="A system argument"
                )
            )
        },
    ),
)