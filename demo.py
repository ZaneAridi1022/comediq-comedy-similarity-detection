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


text1 = "I asked the gym instructor if he could teach me to do the splits.  He replied, “How flexible are you?”  I said, “I can’t make it on Tuesdays.”"
text2 = "Why do we press harder on the remote control when we know the batteries are dying?  It’s like we believe the extra pressure will convince the TV to listen."

records = [
    {
    "id": str(generate_id(text1)),
    "text": text1,
    "comedian": "AA",
    "title": "Best of 2023",
    "language": "en",
    "timestamp": "00:04:12",
    "source_url": "www",
    },
    {
    "id": str(generate_id(text2)),
    "text": text2,
    "comedian": "AA",
    "title": "Best of 2023",
    "language": "en",
    "timestamp": "00:03:12",
    "source_url": "www",
    }
]

index.upsert_records("comedy_snippets", records)

time.sleep(10)
stats = index.describe_index_stats()
print(stats)