from flask import Flask, request, jsonify
from speech_to_text.embeddings import transcribe_audio
from speech_to_text.segmentation import call_gemini_segmentation, save_dict_to_json, extract_jokes
from database.db import upload_text
import os
from speech_to_text.speech import split_words_to_sentences, save_result_json, transcribe_local_audio
import json

app = Flask(__name__)


@app.route("/process_audio/", methods=["POST"])
def process_audio():
    if "file" not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files["file"]
    filename = file.filename
    if not filename or not isinstance(filename, str):
        return jsonify({"error": "No selected file"}), 400

    # save audio file
    save_dir = os.path.join(os.path.dirname(__file__), "transcription", "audio")
    os.makedirs(save_dir, exist_ok=True)
    save_path = os.path.join(save_dir, filename)
    file.save(save_path)

    # remove extension
    filename_no_ext = os.path.splitext(filename)[0]
    # 1. transcribe audio to text
    text = transcribe_audio(filename_no_ext)
    # 2. segment text
    segmentation = call_gemini_segmentation(text)
    # 3. return segmentation result
    return jsonify({"segmentation": segmentation})


@app.route("/save_dict_to_json/", methods=["POST"])
def api_save_dict_to_json():
    if request.is_json:
        req_json = request.get_json()
        data = req_json.get("data")
        filename = req_json.get("filename")
        save_dict_to_json(data, filename)
        return jsonify({"status": "saved"})
    else:
        return jsonify({"error": "Request must be JSON with 'data' and 'filename' fields."}), 400


@app.route("/text_to_db/", methods=["POST"])
def api_text_to_db():
    if not request.is_json:
        return jsonify({"error": "Request must be JSON with 'segmentation' (list) and optional 'comedian' (str) fields."}), 400
    req_json = request.get_json()
    segmentation = req_json.get("segmentation")
    comedian = req_json.get("comedian", "")
    if not isinstance(segmentation, list):
        return jsonify({"error": "'segmentation' must be a list."}), 400
    res = extract_jokes(segmentation, comedian)
    upload_text(res)
    return jsonify({"status": "uploaded", "jokes": res})


def speech_to_text(filename):
    result = transcribe_local_audio(filename)
    output_path = save_result_json(result, filename)
    print(f"Transcription saved to {output_path}")
    sentences = split_words_to_sentences(result)
    # processed_path = save_result_json(sentences, filename + "_processed")
    # print(f"Processed sentences saved to {processed_path}")
    return sentences


if __name__ == "__main__":
    # filename = "show3"
    # test_input = transcribe_audio(filename)
    # output = call_gemini_segmentation(test_input)
    # print(output[:2])
    # save_dict_to_json(output, filename)
    # start Flask service

    base_name = "show3"
    processed_path = os.path.join(os.path.dirname(__file__), "speech_to_text", "results", f"{base_name}_processed.json")
    with open(processed_path, "r", encoding="utf-8") as f:
        processed_sentences = json.load(f)

    input_text = "\n".join([s["text"] for s in processed_sentences if s.get("text")])
    segmentation = call_gemini_segmentation(input_text)
    save_dict_to_json(segmentation, base_name + "_segmentation_elevenlabs")
    print(f"Segmentation saved to speech_to_text/results/{base_name}_segmentation_elevenlabs.json")

    # app.run(host="0.0.0.0", port=5000)