import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.environ.get("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

print("🔍 Model yang tersedia di akun Groq kamu:\n")
print("="*70)

try:
    models = client.models.list()
    for model in models.data:
        print(f"✓ {model.id}")
    print("="*70)
    print(f"\nTotal: {len(models.data)} model tersedia")
except Exception as e:
    print(f"❌ Error: {e}")