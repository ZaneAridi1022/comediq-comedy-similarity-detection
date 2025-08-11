import requests
import json
import os

ANALYZE_URL = "http://localhost:5000/analyze/"

def load_segmentation_data(filename="show3_seg.json"):
    segmentation_path = os.path.join(os.path.dirname(__file__), "..", "speech_to_text", "segmentation_results", filename)
    
    try:
        with open(segmentation_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Segmentation file not found: {segmentation_path}")
        return None
    except json.JSONDecodeError:
        print(f"Invalid JSON in segmentation file: {segmentation_path}")
        return None

def test_analyze_api():
    print("=" * 50)
    print("Testing /analyze/ API")
    print("=" * 50)
    
    segmentation_data = load_segmentation_data()
    if not segmentation_data:
        print("Failed to load segmentation data")
        return False
    
    print(f"Loaded segmentation data with {len(segmentation_data)} chunks")
    
    payload = {
        "segmentation": segmentation_data
    }
    
    try:
        print("Sending segmentation data for analysis...")
        resp = requests.post(ANALYZE_URL, json=payload)
        
        print(f"Status Code: {resp.status_code}")
        
        if resp.status_code == 200:
            result = resp.json()
            print("Success!")
            print(f"Analysis length: {len(result.get('analysis', ''))} characters")

            print("\n" + "="*50)
            print("ANALYSIS RESULT:")
            print("="*50)
            print(result.get('analysis', ''))
            print("="*50)
            
            return True
        else:
            print(f"Error: {resp.text}")
            return False
            
    except Exception as e:
        print(f"Exception: {e}")
        return False

if __name__ == "__main__":
    print("Starting Analysis API Test...")
    print("Make sure the Flask server is running on localhost:5000")
    print()
    
    success = test_analyze_api()
    
    if success:
        print("\nAnalysis test completed successfully!")
    else:
        print("\nAnalysis test failed!") 