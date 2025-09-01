import os
from openai import OpenAI
from dotenv import load_dotenv
from pathlib import Path

# load secrets from parent directory
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# 🔹 Function to get chat answer
def ask_openai(messages):
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages
    )
    return response.choices[0].message.content

# 🔹 Function to generate embeddings from text
def get_embedding(text):
    emb = client.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )
    return emb.data[0].embedding
