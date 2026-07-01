import os
from google import genai
from google.adk.models.google_llm import Gemini

def test_default():
    print("Testing genai.Client()...")
    try:
        client = genai.Client()
        model = Gemini(model_name="gemini-2.5-flash", client=client)
        response = model.generate("Hello, say 'default client works' if you receive this.")
        print("Success default:", response.text)
    except Exception as e:
        print("Failed default:", e)

def test_vertex():
    print("Testing genai.Client(vertexai=True)...")
    try:
        client = genai.Client(vertexai=True)
        model = Gemini(model_name="gemini-2.5-flash", client=client)
        response = model.generate("Hello, say 'vertex client works' if you receive this.")
        print("Success vertex:", response.text)
    except Exception as e:
        print("Failed vertex:", e)

if __name__ == "__main__":
    test_default()
    test_vertex()
