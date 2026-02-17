import google.generativeai as genai
import time

KEY = "REMOVED" # Key 5
MODEL = "gemini-2.5-pro"

def test():
    print(f"Testing {MODEL} with Key 5...")
    genai.configure(api_key=KEY)
    try:
        model = genai.GenerativeModel(MODEL)
        response = model.generate_content("Hello")
        print(f"✅ Success! Response: {response.text}")
    except Exception as e:
        print(f"❌ Failed: {e}")

if __name__ == "__main__":
    test()
