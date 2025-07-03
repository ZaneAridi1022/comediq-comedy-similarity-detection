from pinecone import Pinecone, ServerlessSpec
import os
import dotenv
import uuid
import hashlib
import time


dotenv.load_dotenv()
PINECONE_API_KEY = os.environ.get('PINECONE_API_KEY')
pc = Pinecone(api_key=PINECONE_API_KEY)
index = pc.Index("comedy")


def generate_id(text):
    return hashlib.md5(text.strip().encode('utf-8')).hexdigest()


def upload_text(records, name_space="comedy_snippets"):
    for i in records:
        content = i["text"]
        i["id"] = generate_id(content)

    index.upsert_records(name_space, records)


def search_text(query, top_k=5, name_space="comedy_snippets"):
    # Search the dense index
    results = index.search(
        namespace=name_space,
        query={
            "top_k": top_k * 2,
            "inputs": {
                'text': query
            },
        },
        rerank={
            "model": "bge-reranker-v2-m3",
            "top_n": top_k,
            "rank_fields": ["text"]
        }   
    )

    # Print the results
    for hit in results['result']['hits']:
        print(f"id: {hit['_id']:<5} | score: {round(hit['_score'], 2):<5} | text: {hit['fields']['text']:<50}")
        
    return results


def get_stats():
    stats = index.describe_index_stats()
    return stats


if __name__ == "__main__":
    test_text = [{
        "text": "I used to play piano by ear, but now I use my hands.",
        "comedian": "AA",
        "title": "Test",
        "language": "en",
        "timestamp": "00:11:40",
        "source_url": "www"
    }]

    # upload_text(test_text)
    # time.sleep(5)
    # print(get_stats())

    test_search_text = "I didn’t think I needed a brain transplant—until I gave it a second thought."
    search_text(test_search_text)
