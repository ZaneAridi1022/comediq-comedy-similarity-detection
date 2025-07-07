from database.db import *
from segmentation.segmentation import *


def text_to_db(text, comedian="", timestamp=""):
    output = call_gemini_segmentation(text)
    res = extract_jokes(output)

    res["comedian"] = comedian
    res["timestamp"] = timestamp

    upload_text(res)
    print("Uploading to the database")


if __name__ == "__main__":
    test_input = ""
    text_to_db(test_input)