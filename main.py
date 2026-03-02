import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import argparse
from config import system_prompt

# Import from functions dir
from functions.call_function import call_function
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.write_file import schema_write_file
from functions.run_python_file import schema_run_python_file

def main():
    load_dotenv()

    api_key = os.environ.get("GEMINI_APY_KEY")
    if api_key is None:
        raise RuntimeError("You need to provide a valid API key from Gemini")
    
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable versbose output")
    args = parser.parse_args()
    
    client = genai.Client(api_key=api_key)
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    for _ in range(20):
        g = generate_content(client, messages, args.verbose, args.user_prompt)
        if g.candidates:
            for candidate in g.candidates:
                messages.append(candidate.content)
        if g.function_calls is None:
            print(f"Final response:\n{g.text}")
            return 0
        
    print("Somthing went wrong...")    
    return 1

    
def generate_content(client, messages, verbose, user_prompt):
    functions = types.Tool(function_declarations=[schema_get_files_info, schema_run_python_file, schema_write_file, schema_get_file_content])
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(tools=[functions], system_instruction=system_prompt)
    )
    
    if response.usage_metadata is None:
        raise RuntimeError("Missing usage metadata: response.usage_metadata is None.")
    
    if response.function_calls:
        function_responses = []
        for function_call in response.function_calls:
            function_call_result = call_function(function_call)
            if function_call_result.parts is None:
                raise Exception("call_function should have a non-empty .parts list.")
            if function_call_result.parts[0].function_response is None:
                raise Exception("function_response should not be None")
            if function_call_result.parts[0].function_response.response is None:
                raise Exception("response should not be None")
                    
            if verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")

            function_responses.append(function_call_result.parts[0])
            messages.append(types.Content(role="user", parts=function_responses))

    if verbose:
        print(f"User prompt: {user_prompt}")
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

    return response

if __name__ == "__main__":
    main()
