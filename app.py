from flask import Flask, request, jsonify
from speech_to_text.embeddings import transcribe_audio
from speech_to_text.segmentation import save_dict_to_json, extract_jokes, call_gemini_segmentation
from speech_to_text.segmentation_V2 import Segmentation
from database.db import upload_text
from wrapper import wrapper
import os

app = Flask(__name__)


@app.get("/health")
def health():
    return {"status": "ok"}

    
@app.route("/transcribe/", methods=["POST"])
def api_transcribe():
    if "file" not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files["file"]
    filename = file.filename
    
    if not filename or not isinstance(filename, str):
        return jsonify({"error": "No selected file"}), 400

    # save audio file
    save_dir = os.path.join(os.path.dirname(__file__), "speech_to_text", "audio")
    os.makedirs(save_dir, exist_ok=True)
    save_path = os.path.join(save_dir, filename)
    file.save(save_path)

    # remove extension
    filename_no_ext = os.path.splitext(filename)[0]
    
    try:
        # transcribe audio to text
        transcript_text = transcribe_audio(filename_no_ext)
        if transcript_text is None:
            return jsonify({"error": "Transcription failed"}), 500
        
        return jsonify({
            "status": "success",
            "filename": filename_no_ext,
            "transcript": transcript_text
        })
    except Exception as e:
        return jsonify({"error": f"Transcription error: {str(e)}"}), 500


@app.route("/segment/", methods=["POST"])
def api_segment():
    if "file" not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files["file"]
    filename = file.filename
    if not filename or not isinstance(filename, str):
        return jsonify({"error": "No selected file"}), 400

    save_dir = os.path.join(os.path.dirname(__file__), "speech_to_text", "audio")
    os.makedirs(save_dir, exist_ok=True)
    save_path = os.path.join(save_dir, filename)
    file.save(save_path)

    filename_no_ext = os.path.splitext(filename)[0]
    
    try:
        transcript_text = transcribe_audio(filename_no_ext)
        if transcript_text is None:
            return jsonify({"error": "Transcription failed"}), 500
        
        segmentation_result = Segmentation(filename_no_ext)
        
        return jsonify({
            "status": "success",
            "filename": filename_no_ext,
            "transcript": transcript_text,
            "segmentation": segmentation_result
        })
    except Exception as e:
        return jsonify({"error": f"Segmentation error: {str(e)}"}), 500


@app.route("/process_audio/", methods=["POST"])
def api_process_audio():
    if not request.is_json:
        return jsonify({"error": "Request must be JSON with 'text' field."}), 400
    
    req_json = request.get_json()
    text = req_json.get("text")
    
    if not text or not isinstance(text, str):
        return jsonify({"error": "'text' must be a non-empty string."}), 400
    
    try:
        segmentation_result = call_gemini_segmentation(text)
        
        return jsonify({
            "status": "success",
            "segmentation": segmentation_result
        })
    except Exception as e:
        return jsonify({"error": f"Segmentation error: {str(e)}"}), 500


@app.route("/analyze/", methods=["POST"])
def api_analyze():
    if not request.is_json:
        return jsonify({"error": "Request must be JSON with 'segmentation' field."}), 400
    
    req_json = request.get_json()
    segmentation = req_json.get("segmentation")
    
    if not segmentation or not isinstance(segmentation, list):
        return jsonify({"error": "'segmentation' must be a non-empty list."}), 400
    
    try:
        analysis_result = wrapper(segmentation)
        
        return jsonify({
            "status": "success",
            "analysis": analysis_result
        })
    except Exception as e:
        return jsonify({"error": f"Analysis error: {str(e)}"}), 500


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


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)