import requests
import json

# 1. 测试音频转录接口
AUDIO_PATH = "transcription/audio/show3.wav"  # 替换为实际音频文件路径
PROCESS_AUDIO_URL = "http://localhost:5000/process_audio/"
TEXT_TO_DB_URL = "http://localhost:5000/text_to_db/"

# 上传音频并获取分段结果
with open(AUDIO_PATH, "rb") as f:
    files = {"file": f}
    print(f"Uploading audio: {AUDIO_PATH}")
    resp = requests.post(PROCESS_AUDIO_URL, files=files)
    print("/process_audio/ response:", resp.status_code)
    print(resp.text)
    resp.raise_for_status()
    segmentation = resp.json().get("segmentation")

# 2. 只上传前两个分段到数据库
if segmentation:
    first_two = segmentation[:2]
    payload = {
        "segmentation": first_two,
        "comedian": "test_comedian"
    }
    print("\nUploading first two segmentation results to DB...")
    resp2 = requests.post(TEXT_TO_DB_URL, json=payload)
    print("/text_to_db/ response:", resp2.status_code)
    print(resp2.text)
    resp2.raise_for_status()
else:
    print("No segmentation result to upload to DB.") 