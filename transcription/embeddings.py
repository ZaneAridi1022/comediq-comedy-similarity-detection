# import transformers
# import pinecone
# import torch
import whisperx
# import ffmpeg
import sys
# import pydub
# import librosa
# import pandas
import re
# import nltk
import os
import numpy as np
from typing import Optional

import torch
# from Standup4AI_main.URL_videos import get_standup_video_urls
from torch.nn.utils.rnn import pad_sequence
from resemblyzer import VoiceEncoder, preprocess_wav
from whisperx import align

def regex_sent_tokenize(text):
    # Split at . ! ? followed by space or end of string
    return re.split(r'(?<=[.!?])\s+', text.strip())


# replace directories with your own local ones
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
audio_dir = os.path.join(BASE_DIR, "audio")
transcript_dir = os.path.join(BASE_DIR, "transcripts")
os.makedirs(transcript_dir, exist_ok=True)

# device = "cuda" if torch.cuda.is_available() else "cpu"
# device = "cpu"

def get_default_device():
    return "cuda" if torch.cuda.is_available() else "cpu"

def transcribe_audio(audio_name, transcript_dir=transcript_dir, device=None) -> Optional[str]:
    if device is None:
        device = get_default_device()
    # Initializing transcription models
    # Alignment and encoder models are for timestamps and comedian/audience detection
    model = whisperx.load_model("large-v3", device=device, compute_type="float16" if device=="cuda" else "int8", language="en")
    alignment_model, metadata = whisperx.load_align_model(language_code="en", device=device)
    encoder = VoiceEncoder(device=device)

    try:
        # Step 1: Transcribe
        audio_path = os.path.join(audio_dir, audio_name+".wav")
        audio = whisperx.load_audio(audio_path)
        result = model.transcribe(audio)

        # Step 2: Align for word-level timestamps
        result_aligned = align(result["segments"], alignment_model, metadata, audio, device)
        segments = result_aligned["segments"]

        # Step 3: Load full audio once and build comedian reference embedding
        full_wav = preprocess_wav(audio_path)  # resemblyzer expects 16kHz mono WAV
        sr = 16000

        ref_segments = [s for s in segments if s["end"] - s["start"] >= 5][:3]
        ref_vectors = []
        for s in ref_segments:
            start_sample = int(s["start"] * sr)
            end_sample = int(s["end"] * sr)
            segment_wav = full_wav[start_sample:end_sample]
            ref_vectors.append(encoder.embed_utterance(segment_wav))

        comedian_embedding = np.mean(ref_vectors, axis=0)

        def identify_speaker(seg, full_wav, ref_embedding, sr=16000, threshold=0.4):
            start = seg.get("start", 0.0)
            end = seg.get("end", 0.0)
            try:
                start_sample = int(start * sr)
                end_sample = int(end * sr)
                segment = full_wav[start_sample:end_sample]
                if len(segment) < sr * 0.5:  # less than 0.5s — too short to judge
                    return "Comedian"
                emb = encoder.embed_utterance(segment)
                sim = np.dot(ref_embedding, emb)
                return "Comedian" if sim >= threshold else "Audience"
            except Exception:
                return "Unknown"

        # Step 4: Process segments with speaker labeling
        sentence_outputs = []

        for seg in segments:
            segment_text = seg["text"].strip()
            start = seg.get("start", 0.0)
            end = seg.get("end", 0.0)
            speaker_label = identify_speaker(seg, full_wav, comedian_embedding)

            sentences = regex_sent_tokenize(segment_text)
            duration = end - start

            if len(sentences) == 1:
                sentence_outputs.append(f"[{start:.2f} - {end:.2f}] [{speaker_label}] {sentences[0]}")
            else:
                per_sentence = duration / len(sentences)
                for i, s in enumerate(sentences):
                    s_start = start + i * per_sentence
                    s_end = s_start + per_sentence
                    sentence_outputs.append(f"[{s_start:.2f} - {s_end:.2f}] [{speaker_label}] {s}")

        # Step 5: Save transcript
        transcript_path = os.path.join(transcript_dir, os.path.basename(audio_path).replace(".wav", ".txt"))
        with open(transcript_path, "w", encoding="utf-8") as f:
            f.write("\n".join(sentence_outputs))

        return "\n".join(sentence_outputs)

    except Exception as e:
        print(f"Failed to transcribe {audio_path}: {e}")
        return None

# transcribes every audio file within a directory
# files MUST be in .wav format
# for filename in os.listdir(audio_dir):
#     if filename.endswith(".wav"):
#         audio_path = os.path.join(audio_dir, filename)
#         print(f"Transcribing {filename}...")
#         result_str = transcribe_audio(audio_path, transcript_dir, model, alignment_model, metadata, encoder, device)
#         if result_str:
#             print(result_str)

if __name__ == "__main__":
    print(f"Transcribing show3.wav...")
    result_str = transcribe_audio("show3")
    if result_str:
        print(result_str)
