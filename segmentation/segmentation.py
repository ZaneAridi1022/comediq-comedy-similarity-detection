import google.generativeai as genai
import json
import os
import dotenv
import json
from typing import List, Dict


dotenv.load_dotenv()
GOOGLE_API_KEY = os.environ.get('GOOGLE_API_KEY')


def call_gemini_segmentation(input_text: str, prompt_filename: str = "segmentation_prompt.txt") -> dict:
    # read prompt
    current_dir = os.path.dirname(os.path.abspath(__file__))
    prompt_path = os.path.join(current_dir, prompt_filename)
    with open(prompt_path, "r", encoding="utf-8") as f:
        prompt = f.read().strip()
    
    full_prompt = prompt + "\n\n" + input_text

    genai.configure(api_key=GOOGLE_API_KEY)
    model = genai.GenerativeModel(model_name="models/gemini-2.0-flash")
    response = model.generate_content(full_prompt)
    raw_text = response.text.strip()

    # remove markdown code block
    if raw_text.startswith("```json"):
        raw_text = raw_text.removeprefix("```json").strip()
    if raw_text.startswith("```"):
        raw_text = raw_text.removeprefix("```").strip()
    if raw_text.endswith("```"):
        raw_text = raw_text.removesuffix("```").strip()

    try:
        response_json = json.loads(raw_text)
        return response_json
    except json.JSONDecodeError as e:
        raise ValueError("Reply is not a valid JSON format\n" + raw_text) from e


def save_dict_to_json(data: dict, filename: str) -> None:
    file_path = f"results/{filename}.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def extract_jokes(segmentation_data: List[Dict]) -> List[Dict[str, str]]:
    result = []

    for chunk in segmentation_data:
        for bit in chunk.get("bits", []):
            bit_name = bit.get("bit", "")
            for joke in bit.get("jokes", []):
                setup = joke.get("setup", "")
                punchline = joke.get("punchline", "")
                full_text = setup.strip() + " " + punchline.strip()
                result.append({
                    "text": full_text.strip(),
                    "bit": bit_name
                })

    return result


if __name__ == "__main__":
    test_input = ""
    output = call_gemini_segmentation(test_input)
    res = extract_jokes(output)
    for i in res[:3]:
        print(i)