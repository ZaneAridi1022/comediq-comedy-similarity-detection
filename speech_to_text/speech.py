import os
from dotenv import load_dotenv
from io import BytesIO
from elevenlabs.client import ElevenLabs
import json
import os
import re


def transcribe_local_audio(base_name, language_code="eng"):
    load_dotenv()
    current_dir = os.path.dirname(os.path.abspath(__file__))
    abs_audio_path = os.path.join(current_dir, "audio", f"{base_name}.wav")
    elevenlabs = ElevenLabs(
        api_key=os.getenv("ELEVENLABS_API_KEY"),
    )
    with open(abs_audio_path, "rb") as f:
        audio_data = BytesIO(f.read())
    transcription = elevenlabs.speech_to_text.convert(
        file=audio_data,
        model_id="scribe_v1",
        tag_audio_events=True,
        language_code=language_code,
        diarize=True,
        additional_formats=[{"format": "segmented_json", "max_segment_duration_s": 8}]
    )
    if hasattr(transcription, 'to_dict'):
        result = transcription.to_dict()
    elif hasattr(transcription, '__dict__'):
        result = transcription.__dict__
    else:
        result = dict(transcription)

        
    def to_serializable(obj):
        if hasattr(obj, "to_dict"):
            return obj.to_dict()
        elif hasattr(obj, "dict"):
            return obj.dict()
        elif isinstance(obj, list):
            return [to_serializable(i) for i in obj]
        elif isinstance(obj, dict):
            return {k: to_serializable(v) for k, v in obj.items()}
        else:
            return obj
    return to_serializable(result)


def save_result_json(data, filename_or_path):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    if os.path.isabs(filename_or_path):
        output_path = filename_or_path
    else:
        output_path = os.path.join(base_dir, filename_or_path)
    if not output_path.endswith('.json'):
        output_path += '.json'
    out_dir = os.path.dirname(output_path)
    if out_dir and not os.path.exists(out_dir):
        os.makedirs(out_dir)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return output_path


def split_words_to_sentences(transcript_dict):
    words = transcript_dict.get("words", [])
    sentences = []
    current = {
        "text": "",
        "speaker": None,
        "start": None,
        "end": None
    }
    sentence_end_re = re.compile(r"[.!?？。！]$")
    prev_end = None

    for w in words:
        w_type = w.get("type")
        w_text = w.get("text", "")
        w_speaker = w.get("speaker_id")
        w_start = w.get("start")
        w_end = w.get("end")

        if w_type == "audio_event":
            if current["text"].strip():

                current["end"] = prev_end
                sentences.append(current.copy())
                current = {"text": "", "speaker": None, "start": None, "end": None}
            sentences.append({
                "text": w_text,
                "speaker": w_speaker,
                "start": w_start,
                "end": w_end
            })
            continue

        if current["speaker"] is not None and w_speaker != current["speaker"]:
            if current["text"].strip():
                current["end"] = prev_end
                sentences.append(current.copy())
            current = {"text": "", "speaker": w_speaker, "start": w_start, "end": None}
        elif current["speaker"] is None:
            current["speaker"] = w_speaker
            current["start"] = w_start

        current["text"] += w_text
        prev_end = w_end

        if sentence_end_re.search(w_text):
            current["end"] = w_end
            sentences.append(current.copy())
            current = {"text": "", "speaker": None, "start": None, "end": None}

    if current["text"].strip():
        current["end"] = prev_end
        sentences.append(current.copy())

    return sentences
    

def extract_audio_events(transcript_dict):
    words = transcript_dict.get("words", [])
    event_types = {"laughs", "cheer", "applause", "clapping", "laughing", "cheering"}
    events = []
    for w in words:
        if w.get("type") == "audio_event":
            text_clean = w.get("text", "").lower().strip()
            if text_clean.startswith("(") and text_clean.endswith(")"):
                text_clean = text_clean[1:-1].strip()
            if text_clean in event_types:
                events.append({
                    "type": text_clean,
                    "start": w["start"],
                    "end": w["end"],
                    "speaker_id": w.get("speaker_id")
                })
    events.sort(key=lambda x: x["start"])
    return events


def enrich_jokes_with_events(segmentation, events, window=2.0):

    event_types = ["laughs", "cheer", "applause", "clapping", "laughing", "cheering"]

    def enrich_joke(joke):
        start = joke["start_time"]
        end = joke["end_time"] + window
        counts = {etype: 0 for etype in event_types}
        durations = {etype: 0.0 for etype in event_types}
        for e in events:
            if e["type"] in event_types and e["start"] < end and e["end"] > start:
                counts[e["type"]] += 1
                overlap_start = max(start, e["start"])
                overlap_end = min(end, e["end"])
                durations[e["type"]] += max(0.0, overlap_end - overlap_start)
        joke["event_counts"] = counts
        joke["event_durations"] = durations

    for chunk in segmentation:
        for bit in chunk.get("bits", []):
            for joke in bit.get("jokes", []):
                enrich_joke(joke)
    return segmentation


if __name__ == "__main__":
    base_name = "show3"

    current_dir = os.path.dirname(os.path.abspath(__file__))
    transcript_path = os.path.join(current_dir, "transcripts", f"{base_name}_elevenlabs.json")
    with open(transcript_path, "r", encoding="utf-8") as f:
        result = json.load(f)

    seg_path = os.path.join(os.path.dirname(__file__), "segmentation_results", f"{base_name}.json")
    with open(seg_path, "r", encoding="utf-8") as f:
        seg_data = json.load(f)

    events = extract_audio_events(result)
    # print(events[:10])

    # enrich
    enriched_seg = enrich_jokes_with_events(seg_data, events)

    save_result_json(enriched_seg, f"results/{base_name}_enriched.json")
    print(f"Enriched jokes saved to results/{base_name}_enriched.json")

        