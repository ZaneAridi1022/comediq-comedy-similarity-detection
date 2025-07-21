import requests
import json

# 1. test audio transcription
AUDIO_PATH = "transcription/audio/show3.wav"
PROCESS_AUDIO_URL = "http://localhost:5000/process_audio/"
TEXT_TO_DB_URL = "http://localhost:5000/text_to_db/"

# upload audio
with open(AUDIO_PATH, "rb") as f:
    files = {"file": f}
    print(f"Uploading audio: {AUDIO_PATH}")
    resp = requests.post(PROCESS_AUDIO_URL, files=files)
    print("/process_audio/ response:", resp.status_code)
    print(resp.text)
    resp.raise_for_status()
    segmentation = resp.json().get("segmentation")

# 2. upload to db
if segmentation:
    first_two = segmentation[:2]
    payload = {
        "segmentation": first_two,
        "comedian": "test_comedian"
    }
    print("\nUploading to DB...")
    resp2 = requests.post(TEXT_TO_DB_URL, json=payload)
    print("/text_to_db/ response:", resp2.status_code)
    # print(resp2.text)
    resp2.raise_for_status()
else:
    print("No segmentation result to upload to DB.") 