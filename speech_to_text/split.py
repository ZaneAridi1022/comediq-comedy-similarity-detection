import re
import json
import os
from typing import List, Dict
from sentence_transformers import SentenceTransformer
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


def load_transcript(filename: str) -> List[Dict]:
    """Load transcript file and return structured list"""
    base_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "transcripts")
    file_path = os.path.join(base_dir, f"{filename}.txt")
    
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Transcript file not found: {file_path}")
    
    segments = []
    pattern = r'\[([\d.]+)\s*-\s*([\d.]+)\]\s*\[([^\]]+)\]\s*(.+)'
    
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
                
            match = re.match(pattern, line)
            if match:
                start_time, end_time, speaker, text = match.groups()
                segments.append({
                    'text': text.strip(),
                    'start_time': float(start_time),
                    'end_time': float(end_time),
                    'speaker': speaker.strip()
                })
    
    return segments


def split_by_time(segments: List[Dict], chunk_duration: float = 300.0, min_remaining: float = 60.0) -> List[List[Dict]]:
    """Split transcript by time duration"""
    if not segments:
        return []
    
    chunks = []
    current_chunk = []
    
    for i, segment in enumerate(segments):
        if not current_chunk:
            current_chunk = [segment]
            continue
        
        chunk_start = current_chunk[0]['start_time']
        chunk_duration_so_far = segment['end_time'] - chunk_start
        
        if chunk_duration_so_far > chunk_duration:
            remaining_time = segments[-1]['end_time'] - segment['start_time']
            
            if remaining_time < min_remaining:
                current_chunk.append(segment)
                chunks.append(current_chunk)
                current_chunk = []
            else:
                chunks.append(current_chunk)
                current_chunk = [segment]
        else:
            current_chunk.append(segment)
    
    if current_chunk:
        last_chunk_duration = current_chunk[-1]['end_time'] - current_chunk[0]['start_time']
        if last_chunk_duration < min_remaining and chunks:
            chunks[-1].extend(current_chunk)
        else:
            chunks.append(current_chunk)
    
    return chunks


def optimize_chunk_boundaries(segments: List[Dict], chunks: List[List[Dict]], 
                            window_size: int = 20) -> List[List[Dict]]:
    """Optimize boundaries between adjacent chunks"""
    if len(chunks) <= 1:
        return chunks
    
    model = SentenceTransformer("BAAI/bge-small-en")
    optimized_chunks = [chunks[0]]
    
    for i in range(1, len(chunks)):
        prev_end_idx = _find_segment_index(segments, chunks[i-1][-1])
        curr_start_idx = _find_segment_index(segments, chunks[i][0])
        
        if prev_end_idx is None or curr_start_idx is None:
            optimized_chunks.append(chunks[i])
            continue
        
        # Optimize the split point between chunks
        optimal_split_idx = _find_optimal_split(segments, prev_end_idx, curr_start_idx, model, window_size)
        
        if optimal_split_idx is not None:
            # Rebuild chunks with optimal split point
            optimized_chunks[-1] = _rebuild_chunk(segments, optimized_chunks[-1][0]['start_time'], segments[optimal_split_idx]['start_time'])
            optimized_chunks.append(_rebuild_chunk(segments, segments[optimal_split_idx]['start_time'], chunks[i][-1]['end_time']))
        else:
            optimized_chunks.append(chunks[i])
    
    return optimized_chunks


def _find_segment_index(segments: List[Dict], target_segment: Dict) -> int:
    for i, seg in enumerate(segments):
        if (seg['start_time'] == target_segment['start_time'] and 
            seg['end_time'] == target_segment['end_time'] and 
            seg['text'] == target_segment['text']):
            return i
    return None


def _find_optimal_split(segments: List[Dict], prev_end_idx: int, curr_start_idx: int, 
                       model: SentenceTransformer, window_size: int) -> int:
    # Create window around the split point
    window_start = max(0, prev_end_idx - window_size + 1)
    window_end = min(len(segments), curr_start_idx + window_size)
    
    window_segments = segments[window_start:window_end]
    window_texts = [seg['text'] for seg in window_segments]
    
    if len(window_texts) < 2:
        return None

    embeddings = model.encode(window_texts, normalize_embeddings=True)
    similarities = cosine_similarity(embeddings[:-1], embeddings[1:]).diagonal()

    min_sim_idx = np.argmin(similarities)
    optimal_split_idx = window_start + min_sim_idx + 1

    if optimal_split_idx <= prev_end_idx or optimal_split_idx >= curr_start_idx:
        return None
    
    return optimal_split_idx


def _rebuild_chunk(segments: List[Dict], start_time: float, end_time: float) -> List[Dict]:
    new_chunk = []
    for seg in segments:
        if seg['start_time'] >= start_time and seg['start_time'] < end_time:
            new_chunk.append(seg)
    return new_chunk


def chunks_to_text(chunks: List[List[Dict]]) -> List[Dict]:
    result = []
    
    for i, chunk in enumerate(chunks):
        if not chunk:
            continue
            
        text_lines = []
        for segment in chunk:
            text_lines.append(f"[{segment['start_time']:.2f} - {segment['end_time']:.2f}] [{segment['speaker']}] {segment['text']}")
        
        chunk_text = "\n".join(text_lines)
        chunk_start = chunk[0]['start_time']
        chunk_end = chunk[-1]['end_time']
        chunk_duration = chunk_end - chunk_start
        
        result.append({
            'chunk_id': i,
            'text': chunk_text,
            'start_time': chunk_start,
            'end_time': chunk_end,
            'duration': chunk_duration,
            'segment_count': len(chunk),
            'length': len(chunk_text)
        })
    
    return result


def process_transcript_for_llm(filename: str, chunk_duration: float = 300.0, min_remaining: float = 60.0, 
                             optimize_boundaries: bool = True) -> List[Dict]:
    segments = load_transcript(filename)
    chunks = split_by_time(segments, chunk_duration, min_remaining)
    
    if optimize_boundaries and len(chunks) > 1:
        print("Optimizing chunk boundaries...")
        chunks = optimize_chunk_boundaries(segments, chunks)
    
    text_chunks = chunks_to_text(chunks)
    return text_chunks


if __name__ == "__main__":
    result = process_transcript_for_llm("show4", chunk_duration=300.0, min_remaining=60.0, optimize_boundaries=True)
    print(f"Processed {len(result)} chunks")
    
    for i, chunk in enumerate(result):
        print(f"\nChunk {i+1}: {chunk['segment_count']} segments, {chunk['duration']:.1f}s")
        
        # Get first and last segments from the chunk text
        lines = chunk['text'].split('\n')
        if lines:
            print(f"First: {lines[0]}")
            print(f"Last:  {lines[-1]}")
