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
        "title": "Test",
        "language": "en",
        "timestamp": "00:03:12",
        "source_url": "www",
    },
    {
        "id": str(generate_id(text2)),
        "text": text2,
        "comedian": "AA",
        "title": "Test",
        "language": "en",
        "timestamp": "00:03:12",
        "source_url": "www",
    },
    {
        "id": str(generate_id("My therapist says I have a preoccupation with vengeance. We'll see about that.")),
        "text": "My therapist says I have a preoccupation with vengeance. We'll see about that.",
        "comedian": "AA",
        "title": "Test",
        "language": "en",
        "timestamp": "00:01:45",
        "source_url": "www",
    },
    {
        "id": str(generate_id("I bought a dog from a blacksmith. As soon as I got it home, it made a bolt for the door.")),
        "text": "I bought a dog from a blacksmith. As soon as I got it home, it made a bolt for the door.",
        "comedian": "AA",
        "title": "Test",
        "language": "en",
        "timestamp": "00:05:27",
        "source_url": "www",
    },
    {
        "id": str(generate_id("I told my boss three companies were after me, so I need a raise. Turns out he was only willing to match the offer from the electric, gas, and water companies.")),
        "text": "I told my boss three companies were after me, so I need a raise. Turns out he was only willing to match the offer from the electric, gas, and water companies.",
        "comedian": "AA",
        "title": "Test",
        "language": "en",
        "timestamp": "00:07:10",
        "source_url": "www",
    },
    {
        "id": str(generate_id("I wasn’t originally going to get a brain transplant, but then I changed my mind.")),
        "text": "I wasn’t originally going to get a brain transplant, but then I changed my mind.",
        "comedian": "AA",
        "title": "Test",
        "language": "en",
        "timestamp": "00:09:03",
        "source_url": "www",
    }

]

index.upsert_records("comedy_snippets", records)

time.sleep(10)
stats = index.describe_index_stats()
print(stats)