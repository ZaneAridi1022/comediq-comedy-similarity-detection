from speech_to_text.embeddings import transcribe_audio
from speech_to_text.split import process_transcript_for_llm
from speech_to_text.segmentation_V2 import Segmentation
import google.generativeai as genai
import os
from dotenv import load_dotenv
import json

load_dotenv()

api_key = os.getenv('GOOGLE_API_KEY')
genai.configure(api_key=api_key)

def load_prompt(filename: str) -> str:
    prompt_path = os.path.join(os.path.dirname(__file__), filename)
    with open(prompt_path, 'r', encoding='utf-8') as f:
        return f.read()

model = genai.GenerativeModel('gemini-2.0-flash')
wrapper_prompt = load_prompt('wrapper_prompt.txt')


def wrapper(text: str):
    full_prompt = wrapper_prompt + "\n\nTranscript:\n" + str(text)
    response = model.generate_content(full_prompt)
    response = response.text.strip()
    # with open(f"reports/{file_name}.txt", 'w', encoding='utf-8') as f:
    #     f.write(response)
    return(response)


if __name__ == "__main__":
    file_name = "show3"
    transcribe_audio(file_name)
    text = Segmentation(file_name)
    print(wrapper(text))