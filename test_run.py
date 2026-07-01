import os
import asyncio

# Configure environment variables for Vertex AI Client initialization
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "True"
os.environ["GOOGLE_CLOUD_PROJECT"] = "arsanjani-genai"
os.environ["GOOGLE_CLOUD_LOCATION"] = "us-central1"

from google import genai
from google.genai import types
from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.runners import InMemoryRunner

async def main():
    model = Gemini(model_name="gemini-2.5-flash")

    agent = LlmAgent(
        model=model,
        name="Greeter",
        description="Greets the user",
        instruction="Greet the user warmly."
    )

    runner = InMemoryRunner(agent=agent, app_name="agents")
    session_id = "test-session"
    user_id = "test-user"

    await runner.session_service.create_session(
        app_name="agents",
        user_id=user_id,
        session_id=session_id
    )

    new_message = types.Content(
        role="user",
        parts=[types.Part.from_text(text="Hello there!")]
    )

    print("Running agent...")
    async for event in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=new_message
    ):
        print(f"Event author: {event.author}")
        print(f"Event type: {type(event)}")
        print(f"Event model_fields: {event.model_fields.keys()}")
        print(f"Event dict: {event.model_dump(exclude_none=True)}")
        if hasattr(event, "text") and event.text:
            print(f"Event text: {event.text}")

if __name__ == "__main__":
    asyncio.run(main())
