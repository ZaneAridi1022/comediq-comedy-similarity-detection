import requests
import json

AUDIO_PATH = "speech_to_text/audio/show3.wav"
SEGMENT_URL = "http://localhost:5000/segment/"

with open(AUDIO_PATH, "rb") as f:
    files = {"file": f}
    print(f"Uploading audio: {AUDIO_PATH}")
    resp = requests.post(SEGMENT_URL, files=files)
    print("/segment/ response:", resp.status_code)
    
    if resp.status_code == 200:
        result = resp.json()
        print("Success!")
        print(f"Filename: {result.get('filename')}")
        print(f"Transcript length: {len(result.get('transcript', ''))} characters")
        
        segmentation = result.get('segmentation', [])
        print(f"Segmentation chunks: {len(segmentation)}")

        print("\n" + "="*50)
        print("COMPLETE SEGMENTATION RESULT:")
        print("="*50)
        print(json.dumps(segmentation, indent=2, ensure_ascii=False))
        print("="*50)
        
        if segmentation:
            first_chunk = segmentation[0]
            print(f"\nFirst chunk: {first_chunk.get('chunk', 'N/A')}")
            print(f"Bits in first chunk: {len(first_chunk.get('bits', []))}")
            
            if first_chunk.get('bits'):
                first_bit = first_chunk['bits'][0]
                print(f"First bit: {first_bit.get('bit', 'N/A')}")
                print(f"Jokes in first bit: {len(first_bit.get('jokes', []))}")
    else:
        print("Error:", resp.text)
        resp.raise_for_status() 