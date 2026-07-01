import os
from google import genai
from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini

client = genai.Client(vertexai=True)
model = Gemini(model_name="gemini-2.5-flash", client=client)

agent = LlmAgent(
    model=model,
    name="Test_Agent",
    description="Test",
    instruction="Test"
)

# Print all methods/attributes of the agent instance
print("Instance attributes/methods:")
for name in dir(agent):
    if not name.startswith("__"):
        try:
            val = getattr(agent, name)
            print(f"  {name}: {type(val)} - {getattr(val, '__doc__', '')[:80]}")
        except Exception as e:
            print(f"  {name}: error {e}")
