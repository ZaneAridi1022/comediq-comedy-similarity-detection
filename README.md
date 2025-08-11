# Comedy Similarity Detection

A comprehensive AI-powered tool for analyzing stand-up comedy performances, extracting joke structures, and providing performance insights.


## Process Flow

### 1. Audio Upload & Preprocessing
- **Input**: Audio files (WAV)
- **Technology**: Flask web server with file upload handling
- **Output**: Saved audio file ready for processing

### 2. Speech-to-Text Transcription
- **Technology**: WhisperX (OpenAI's Whisper with word-level timestamps)
- **Features**: 
  - Word-level timestamp alignment
  - Speaker identification (Comedian vs Audience)
- **Output**: Timestamped transcript with speaker labels

### 3. Time-based Segmentation
- **Technology**: Sentence Transformers
- **Process**:
  - Split long transcripts into manageable chunks (default: 300 seconds)
  - Optimize chunk boundaries using semantic similarity
  - Maintain temporal coherence and logical flow
- **Output**: Time-segmented transcript chunks

### 4. AI-powered Content Analysis
- **Technology**: Google Gemini 2.0 Flash
- **Process**:
  - Extract joke structures (setup/punchline)
  - Identify comedic bits and themes
  - Maintain timing information
- **Output**: Structured comedy bits with joke-level detail

### 5. Hierarchical Organization
- **Technology**: Google Gemini 2.0 Flash
- **Process**:
  - Group related bits into thematic chunks
  - Create three-level hierarchy: Chunk → Bit → Joke
- **Output**: Complete hierarchical structure

### 6. Performance Analysis & Insights
- **Technology**: Custom wrapper with Gemini analysis
- **Features**:
  - Laughs per minute (LPM) calculation
  - Most/least effective joke identification
  - Performance rating (1-10 scale)
  - Actionable improvement recommendations
- **Output**: Comprehensive performance report


## API Endpoints

### `/transcribe/` (POST)
- **Input**: Audio file
- **Output**: Transcribed text with timestamps and speaker labels

### `/segment/` (POST)
- **Input**: Audio file
- **Output**: Complete hierarchical segmentation (chunk/bit/joke structure)

### `/process_audio/` (POST)
- **Input**: Transcribed text
- **Output**: Segmentation result for text input

### `/text_to_db/` (POST)
- **Input**: Segmentation data + comedian name
- **Output**: Vector database storage confirmation

### `/save_dict_to_json/` (POST)
- **Input**: Data + filename
- **Output**: JSON file save confirmation


## Output Format

### Segmentation Structure
```json
[
  {
    "chunk": "Relationships",
    "bits": [
      {
        "bit": "Dating Apps",
        "jokes": [
          {
            "setup": "I tried dating apps...",
            "punchline": "But everyone just wants to swipe right on my dog.",
            "start_time": 45.2,
            "end_time": 52.8
          }
        ]
      }
    ]
  }
]
```

