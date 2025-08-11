import json
import os
from typing import List, Dict, Any
import google.generativeai as genai
from .split import process_transcript_for_llm
from dotenv import load_dotenv

class SegmentationV2:
    def __init__(self, api_key: str = None):
        # Load .env file
        load_dotenv()
        
        if api_key:
            genai.configure(api_key=api_key)
        else:
            # Try to get API key from environment variables
            api_key = os.getenv('GOOGLE_API_KEY')
            if not api_key:
                raise ValueError("Please provide Gemini API key or set GOOGLE_API_KEY in .env file")
            genai.configure(api_key=api_key)
        
        self.model = genai.GenerativeModel('gemini-2.0-flash')
        self.bits_prompt = self._load_prompt('bits_prompt.txt')
        self.chunk_prompt = self._load_prompt('chunk_promt.txt')
    
    def _load_prompt(self, filename: str) -> str:
        """Load prompt file"""
        prompt_path = os.path.join(os.path.dirname(__file__), filename)
        with open(prompt_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def split_transcript(self, filename: str, chunk_duration: float = 300.0, 
                              min_remaining: float = 60.0, optimize_boundaries: bool = True) -> List[Dict]:
        print(f"Splitting transcript: {filename}")
        chunks = process_transcript_for_llm(
            filename, 
            chunk_duration=chunk_duration,
            min_remaining=min_remaining,
            optimize_boundaries=optimize_boundaries
        )
        print(f"Split complete, {len(chunks)} chunks")
        return chunks
    
    def process_chunk_with_bits_prompt(self, chunk: Dict) -> List[Dict]:
        try:
            # Build complete prompt
            full_prompt = self.bits_prompt + "\n\nTranscript:\n" + chunk['text']
            
            # Call Gemini API
            response = self.model.generate_content(full_prompt)
            
            # Parse JSON response
            if response.text:
                # Try to extract JSON part
                text = response.text.strip()
                if text.startswith('[') and text.endswith(']'):
                    bits_data = json.loads(text)
                else:
                    # If response is not pure JSON, try to extract JSON part
                    start_idx = text.find('[')
                    end_idx = text.rfind(']') + 1
                    if start_idx != -1 and end_idx != 0:
                        json_text = text[start_idx:end_idx]
                        bits_data = json.loads(json_text)
                    else:
                        print(f"Cannot parse chunk {chunk['chunk_id']} response")
                        return []
                
                return bits_data
            else:
                print(f"Chunk {chunk['chunk_id']} processing failed: empty response")
                return []
                
        except json.JSONDecodeError as e:
            print(f"Chunk {chunk['chunk_id']} JSON parsing failed: {e}")
            print(f"Response content: {response.text[:200]}...")
            return []
        except Exception as e:
            print(f"Chunk {chunk['chunk_id']} processing failed: {e}")
            return []
    
    def process_all_chunks(self, chunks: List[Dict]) -> List[Dict]:
        all_bits = []
        
        for i, chunk in enumerate(chunks):
            print(f"Processing chunk {i+1}/{len(chunks)} (ID: {chunk['chunk_id']})")
            bits = self.process_chunk_with_bits_prompt(chunk)
            all_bits.extend(bits)
            print(f"Chunk {chunk['chunk_id']} complete, got {len(bits)} bits")
        
        return all_bits
    
    def collect_all_bits(self, all_bits: List[Dict]) -> List[Dict]:
        # Return all bits list directly
        return all_bits
    
    def process_transcript(self, filename: str, chunk_duration: float = 300.0, 
                          min_remaining: float = 60.0, optimize_boundaries: bool = True) -> List[Dict]:
        print("=" * 50)
        print("Start processing transcript")
        print("=" * 50)
        
        # Step 1: Split text
        print("\nStep 1: Split transcript")
        chunks = self.split_transcript(filename, chunk_duration, min_remaining, optimize_boundaries)
        
        # Step 2: Process all chunks
        print("\nStep 2: Process all chunks with bits prompt")
        all_bits = self.process_all_chunks(chunks)
        
        # Step 3: Collect all bits results
        print("\nStep 3: Collect all bits results")
        all_bits_result = self.collect_all_bits(all_bits)
        
        print("\n" + "=" * 50)
        print("First three steps complete")
        print(f"Total bits: {len(all_bits_result)}")
        print("=" * 50)
        
        return all_bits_result
    
    def process_bits_with_chunk_prompt(self, bits_list: List[Dict]) -> List[Dict]:
        try:
            # Extract all bit names
            bit_names = [bit['bit'] for bit in bits_list]
            bits_text = "\n".join([f"- {name}" for name in bit_names])
            
            # Build complete prompt
            full_prompt = self.chunk_prompt + "\n\n" + bits_text
            
            # Call Gemini API
            response = self.model.generate_content(full_prompt)
            
            # Parse JSON response
            if response.text:
                text = response.text.strip()
                if text.startswith('[') and text.endswith(']'):
                    chunks_data = json.loads(text)
                else:
                    # Try to extract JSON part
                    start_idx = text.find('[')
                    end_idx = text.rfind(']') + 1
                    if start_idx != -1 and end_idx != 0:
                        json_text = text[start_idx:end_idx]
                        chunks_data = json.loads(json_text)
                    else:
                        print("Cannot parse chunk prompt response")
                        return []
                
                return chunks_data
            else:
                print("Chunk prompt processing failed: empty response")
                return []
                
        except json.JSONDecodeError as e:
            print(f"Chunk prompt JSON parsing failed: {e}")
            print(f"Response content: {response.text[:200]}...")
            return []
        except Exception as e:
            print(f"Chunk prompt processing failed: {e}")
            return []
    
    def integrate_bits_and_chunks(self, bits_list: List[Dict], chunks_result: List[Dict]) -> List[Dict]:
        # Create mapping from bit name to complete bit info
        bit_map = {}
        for bit in bits_list:
            bit_map[bit['bit']] = bit
        
        # Build final result
        integrated_result = []
        
        for chunk in chunks_result:
            chunk_name = chunk['chunk']
            chunk_bits = chunk['bits']  # This is a list of bit names
            
            # Build complete bits info for each chunk
            integrated_bits = []
            for bit_name in chunk_bits:
                if bit_name in bit_map:
                    # Copy bit info but remove chunk-related fields
                    bit_info = bit_map[bit_name].copy()
                    # Remove chunk-related fields to maintain original structure
                    bit_info.pop('chunk_id', None)
                    bit_info.pop('chunk_start_time', None)
                    bit_info.pop('chunk_end_time', None)
                    integrated_bits.append(bit_info)
                else:
                    print(f"Warning: Bit '{bit_name}' not found in bits list")
            
            # Build complete chunk structure
            integrated_chunk = {
                "chunk": chunk_name,
                "bits": integrated_bits
            }
            
            integrated_result.append(integrated_chunk)
        
        return integrated_result
    
    def save_results(self, results: List[Dict], filename: str):
        output_dir = os.path.join(os.path.dirname(__file__), "segmentation_results")
        os.makedirs(output_dir, exist_ok=True)
        
        output_path = os.path.join(output_dir, f"{filename}_seg.json")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        print(f"Results saved")


def Segmentation(filename: str):
    # Initialize processor
    processor = SegmentationV2()
    
    # Process show3
    print(f"Start processing {filename}...")
    bits_results = processor.process_transcript(filename)
    # print(bits_results)
    
    # Save bits results
    # processor.save_results(bits_results, filename)  # Remove bits result saving
    
    # Step 4: Process bits with chunk prompt
    print("\n" + "=" * 50)
    print("Step 4: Process bits with chunk prompt")
    print("=" * 50)
    
    chunks_result = processor.process_bits_with_chunk_prompt(bits_results)
    
    # Print results
    # print("\nFinal chunks result:")
    
    # Integrate bits and chunks results
    print("\n" + "=" * 50)
    print("Integrate bits and chunks results")
    print("=" * 50)
    
    integrated_result = processor.integrate_bits_and_chunks(bits_results, chunks_result)
    
    # Print integrated results
    print("\nIntegrated complete structure:")
    
    # Save final results to segmentation_results
    processor.save_results(integrated_result, filename)
    return integrated_result


if __name__ == "__main__":
    Segmentation("show4") 