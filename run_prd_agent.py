import os
import asyncio
import time

# Configure environment variables for Vertex AI Client initialization
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "True"
os.environ["GOOGLE_CLOUD_PROJECT"] = "arsanjani-genai"
os.environ["GOOGLE_CLOUD_LOCATION"] = "us-central1"

from google import genai
from google.genai import types
from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.runners import InMemoryRunner

async def run_prd_agent():
    # Load input synthesis (Structural Context Core)
    input_file = "artifacts/01_synthesis.md"
    if not os.path.exists(input_file):
        raise FileNotFoundError(f"Input file not found: {input_file}. Please run the ingestion step first.")
    
    with open(input_file, "r", encoding="utf-8") as f:
        context_core = f.read()

    print(f"Loaded Structural Context Core from {input_file} ({len(context_core)} characters)")

    model = Gemini(model_name="gemini-2.5-pro")

    prd_agent = LlmAgent(
        model=model,
        name="PRD_Agent",
        description="Lead Product Architect",
        instruction="Transform the unified semantic model into a rigorous PRD. Define success metrics, scope boundaries, and cross-functional pillars."
    )

    runner = InMemoryRunner(agent=prd_agent, app_name="prd_app")
    user_id = "prd-runner-user"
    session_id = f"prd-session-{int(time.time())}"

    await runner.session_service.create_session(
        app_name="prd_app",
        user_id=user_id,
        session_id=session_id
    )

    prd_msg = types.Content(
        role="user",
        parts=[types.Part.from_text(
            text=f"Based on the following Structural Context Core, generate a detailed Product Requirement Document (PRD):\n\n{context_core}"
        )]
    )

    print("Running PRD Agent (Gemini 2.5 Pro)...")
    start_time = time.time()
    
    output_text = []
    async for event in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=prd_msg
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    output_text.append(part.text)

    prd_document = "".join(output_text)
    duration = time.time() - start_time

    os.makedirs("artifacts", exist_ok=True)
    output_file = "artifacts/02_prd.md"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(prd_document)

    print(f"\n✅ PRD generation completed in {duration:.2f}s!")
    print(f"Saved PRD to {output_file} ({len(prd_document)} characters)\n")
    print("--- PRD Preview (First 500 characters) ---")
    print(prd_document[:500] + "...")

if __name__ == "__main__":
    asyncio.run(run_prd_agent())
