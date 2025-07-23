import google.generativeai as genai
import json
import os
import dotenv
import json
from typing import List, Dict


dotenv.load_dotenv()
GOOGLE_API_KEY = os.environ.get('GOOGLE_API_KEY')


def call_gemini_segmentation(input_text, prompt_filename: str = "segmentation_prompt.txt") -> List[Dict]:
    # read prompt
    current_dir = os.path.dirname(os.path.abspath(__file__))
    prompt_path = os.path.join(current_dir, prompt_filename)
    with open(prompt_path, "r", encoding="utf-8") as f:
        prompt = f.read().strip()
    
    full_prompt = prompt + "\n\n" + input_text

    genai.configure(api_key=GOOGLE_API_KEY)
    model = genai.GenerativeModel(model_name="models/gemini-2.0-flash")
    response = model.generate_content(full_prompt, generation_config=genai.types.GenerationConfig(temperature=0))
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
        # print(response_json)
        return response_json
    except json.JSONDecodeError as e:
        raise ValueError("Reply is not a valid JSON format\n" + raw_text) from e


def save_dict_to_json(data: list, filename: str) -> None:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(BASE_DIR, f"segmentation_results/{filename}.json") 
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def extract_jokes(segmentation_data: List[Dict], comedian: str = "") -> List[Dict[str, str]]:
    result = []

    for chunk in segmentation_data:
        chunk_name = chunk.get("chunk", "")
        for bit in chunk.get("bits", []):
            bit_name = bit.get("bit", "")
            for joke in bit.get("jokes", []):
                setup = joke.get("setup") or ""
                punchline = joke.get("punchline") or ""
                start_time = joke.get("start_time") or ""
                end_time = joke.get("end_time") or ""

                full_text = setup.strip() + " " + punchline.strip()
                result.append({
                    "text": full_text.strip(),
                    "bit": bit_name,
                    "comedian": comedian,
                    "setup": setup,
                    "punchline": punchline,
                    "start_time": start_time,
                    "end_time": end_time,
                    "chunk": chunk_name
                })

    return result


if __name__ == "__main__":
    filename = "show4"
    text_path = os.path.join(os.path.dirname(__file__), "transcripts", f"{filename}.txt")
    with open(text_path, "r", encoding="utf-8") as f:
        input_text = f.read()

    output = call_gemini_segmentation(input_text)
    res = extract_jokes(output)
    # for i in res[:3]:
    #     print(i)
    save_dict_to_json(output, filename)