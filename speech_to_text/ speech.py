import json

def process_output(filepath):
    with open(filepath, 'r') as f:
        data = json.load(f)
    
    for i in data["segments"]:
        i.pop("words")

    return data


if __name__ == "__main__":
    process_output("results/show3_eng.json")
        