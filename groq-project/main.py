import os
import sys
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

# Cek apakah API key ada
api_key = os.environ.get("GROQ_API_KEY")
if not api_key:
    print("❌ Error: GROQ_API_KEY tidak ditemukan di file .env")
    print("Pastikan file .env berisi: GROQ_API_KEY=gsk_xxxxxxxx")
    sys.exit(1)

# Setup Groq client
client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)

# Daftar model yang TERSEDIA di akun kamu (sesuai hasil check_models.py)
MODELS = {
    "1": {"name": "qwen/qwen3.8-27b", "desc": "⭐ Model Qwen terbaru - Terbaik untuk chat (Rekomendasi)"},
    "2": {"name": "openai/gpt-oss-120b", "desc": "Model OpenAI OSS 120B - Sangat powerful"},
    "3": {"name": "groq/compound", "desc": "Model Compound dari Groq"},
    "4": {"name": "qwen/qwen3.6-27b", "desc": "Model Qwen versi 3.6"},
    "5": {"name": "openai/gpt-oss-20b", "desc": "Model OpenAI OSS 20B - Lebih cepat"},
    "6": {"name": "groq/compound-mini", "desc": "Model Compound Mini - Paling cepat"},
}

def pilih_model():
    """Tampilkan menu pilihan model"""
    print("\n" + "="*70)
    print("🤖 PILIH MODEL AI (Model yang tersedia di akun kamu)")
    print("="*70)
    for key, model in MODELS.items():
        print(f"{key}. {model['name']}")
        print(f"   → {model['desc']}")
    print("="*70)
    
    pilihan = input("\nPilih nomor model (1-6) [Enter untuk default=1]: ").strip()
    if pilihan in MODELS:
        return MODELS[pilihan]["name"]
    else:
        print("✅ Menggunakan model default: qwen/qwen3.8-27b")
        return "qwen/qwen3.8-27b"

def chat_mode(model_name):
    """Mode chat interaktif"""
    print(f"\n Menggunakan model: {model_name}")
    print("💡 Ketik 'exit' atau 'quit' untuk keluar")
    print("💡 Ketik 'clear' untuk menghapus riwayat chat")
    print("="*70)
    
    # Riwayat percakapan
    messages = [
        {"role": "system", "content": "Kamu adalah asisten AI yang ramah dan membantu. Jawab dalam bahasa Indonesia yang baik dan benar."}
    ]
    
    while True:
        try:
            # Input dari user
            user_input = input("\n👤 Kamu: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ['exit', 'quit', 'keluar']:
                print("\n👋 Sampai jumpa!")
                break
            
            if user_input.lower() == 'clear':
                messages = [messages[0]]  # Simpan system prompt saja
                print("\n🗑️ Riwayat chat dihapus!")
                continue
            
            # Tambahkan pesan user ke riwayat
            messages.append({"role": "user", "content": user_input})
            
            # Kirim ke Groq API dengan streaming
            print("\n🤖 AI: ", end="", flush=True)
            
            try:
                stream = client.chat.completions.create(
                    model=model_name,
                    messages=messages,
                    temperature=0.7,
                    max_tokens=1024,
                    stream=True  # Streaming untuk respons real-time
                )
                
                # Tampilkan respons secara real-time
                full_response = ""
                for chunk in stream:
                    if chunk.choices[0].delta.content:
                        content = chunk.choices[0].delta.content
                        print(content, end="", flush=True)
                        full_response += content
                
                print()  # New line setelah respons selesai
                
                # Tambahkan respons AI ke riwayat
                messages.append({"role": "assistant", "content": full_response})
                
            except Exception as api_error:
                print(f"\n\n❌ Error dari API: {api_error}")
                print("💡 Coba model lain atau periksa API key")
                # Hapus pesan user terakhir dari riwayat
                messages.pop()
                continue
            
        except KeyboardInterrupt:
            print("\n\n👋 Program dihentikan. Sampai jumpa!")
            break
        except Exception as e:
            print(f"\n❌ Error: {str(e)}")
            print("💡 Coba lagi atau periksa koneksi internet dan API key")

def single_question_mode(model_name):
    """Mode pertanyaan tunggal"""
    print(f"\n🚀 Menggunakan model: {model_name}")
    print("="*70)
    
    question = input("\n❓ Masukkan pertanyaan: ").strip()
    
    if not question:
        print("❌ Pertanyaan kosong!")
        return
    
    print("\n⏳ Memproses...\n")
    
    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": "Kamu adalah asisten AI yang ramah dan membantu. Jawab dalam bahasa Indonesia yang baik dan benar."},
                {"role": "user", "content": question}
            ],
            temperature=0.7,
            max_tokens=1024
        )
        
        print("="*70)
        print("✅ JAWABAN:")
        print("="*70)
        print(response.choices[0].message.content)
        print("="*70)
        
    except Exception as e:
        print(f"❌ Error: {e}")

def main():
    """Fungsi utama"""
    print("\n" + "="*70)
    print("🚀 GROQ AI CHATBOT")
    print("="*70)
    print("Selamat datang! Pilih mode yang ingin digunakan:\n")
    print("1. 💬 Chat Mode (Interaktif, bisa tanya jawab terus-menerus)")
    print("2. ❓ Single Question (Tanya sekali, dapat jawaban)")
    print("="*70)
    
    mode = input("\nPilih mode (1 atau 2) [Enter untuk default=1]: ").strip()
    
    # Pilih model
    model_name = pilih_model()
    
    # Jalankan mode yang dipilih
    if mode == "2":
        single_question_mode(model_name)
    else:
        chat_mode(model_name)

if __name__ == "__main__":
    main()