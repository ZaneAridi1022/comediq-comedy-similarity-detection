from database.db import *
from segmentation.segmentation import *
from transcription.embeddings import *


def text_to_db(text, comedian=""):
    output = call_gemini_segmentation(text)
    res = extract_jokes(output, comedian)
    
    upload_text(res[:3])
    print("Uploading to the database")


if __name__ == "__main__":
    filename = "show3"
    test_input = transcribe_audio(filename, device="cuda")
    output = call_gemini_segmentation(test_input)
    save_dict_to_json(output, filename)