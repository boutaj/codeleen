import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import argparse
from config import system_prompt

# Import from functions dir
from functions.get_files_info import schema_get_files_info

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
    functions = types.Tool(function_declarations=[schema_get_files_info])
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(tools=[functions], system_instruction=system_prompt, temperature=0)
    )
    
    if response.usage_metadata is None:
        raise RuntimeError("Missing usage metadata: response.usage_metadata is None.")
    
    if response.function_calls is None:
        print(f"Response: {response.text}")
    else:
        for function_call in response.function_calls:
            print(f"Calling function: {function_call.name}({function_call.args})")

    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

if __name__ == "__main__":
    main()
