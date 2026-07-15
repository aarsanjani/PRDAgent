import os
import asyncio
import time
from google import genai
from google.genai import types
from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.runners import InMemoryRunner

# Configure environment variables for Vertex AI Client initialization
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "True"
os.environ["GOOGLE_CLOUD_PROJECT"] = "arsanjani-genai"
os.environ["GOOGLE_CLOUD_LOCATION"] = "us-central1"

async def run_agent_and_get_output(agent: LlmAgent, app_name: str, user_id: str, session_id: str, new_message: types.Content) -> str:
    """Runs an agent in a dedicated in-memory session and returns the combined response text."""
    max_retries = 5
    backoff = 3.0
    
    for attempt in range(1, max_retries + 1):
        try:
            current_session_id = f"{session_id}-{attempt}"
            runner = InMemoryRunner(agent=agent, app_name=app_name)
            await runner.session_service.create_session(
                app_name=app_name,
                user_id=user_id,
                session_id=current_session_id
            )
            
            output_text = []
            async for event in runner.run_async(
                user_id=user_id,
                session_id=current_session_id,
                new_message=new_message
            ):
                if event.content and event.content.parts:
                    for part in event.content.parts:
                        if part.text:
                            output_text.append(part.text)
                            
            if not output_text:
                raise RuntimeError("Model returned empty response.")
                
            return "".join(output_text)
        except Exception as e:
            err_str = str(e)
            is_retriable = any(kw in err_str for kw in [
                "429", "503", "RESOURCE_EXHAUSTED", "UNAVAILABLE", 
                "DECODE_PREEMPTED", "Preempted", "UNABLE_TO_RETRY", 
                "Rate limit", "Quota", "empty response", "overloaded", "stream payload"
            ])
            if attempt < max_retries and is_retriable:
                print(f"[{agent.name}] Encountered retriable error (Attempt {attempt}/{max_retries}): {err_str[:120]}... Retrying in {backoff}s...")
                await asyncio.sleep(backoff)
                backoff *= 2.0
            else:
                raise

class ProductPipelineHarness:
    def __init__(self, agents_portfolio: dict):
        self.agents = agents_portfolio
        
    async def execute_pipeline(self, user_id: str, base_session_id: str) -> dict:
        # Create output directory
        os.makedirs("artifacts", exist_ok=True)
        
        print("\n--- PHASE 1: Synthesize Ingestion ---")
        parts = [
            types.Part.from_text(text="Analyze the following meeting transcript, legacy spec document, and system architecture diagram to produce the unified Structural Context Core model.")
        ]
        
        # Load transcript
        with open("sample_inputs/meeting_transcript.txt", "r", encoding="utf-8") as f:
            transcript_text = f.read()
        parts.append(types.Part.from_text(text=f"=== Kickoff Sync Transcript ===\n{transcript_text}"))
        
        # Load legacy spec
        with open("sample_inputs/antigravity_1.0_functional_spec.txt", "r", encoding="utf-8") as f:
            spec_text = f.read()
        parts.append(types.Part.from_text(text=f"=== Antigravity 1.0 Legacy Functional Specification ===\n{spec_text}"))
        
        # Load diagram image
        with open("sample_inputs/antigravity_core_architecture.jpg", "rb") as f:
            image_bytes = f.read()
        parts.append(types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg"))
        
        ingestion_msg = types.Content(role="user", parts=parts)
        
        print("Running Ingestion Agent...")
        context_core = await run_agent_and_get_output(
            agent=self.agents["ingestion"],
            app_name="ingestion_app",
            user_id=user_id,
            session_id=f"{base_session_id}-ingestion",
            new_message=ingestion_msg
        )
        with open("artifacts/01_synthesis.md", "w", encoding="utf-8") as f:
            f.write(context_core)
        print("Ingestion synthesis written to artifacts/01_synthesis.md")
        
        print("\n--- PHASE 2: PRD Generation ---")
        prd_msg = types.Content(
            role="user",
            parts=[types.Part.from_text(text=f"Based on the following Structural Context Core, generate a detailed Product Requirement Document (PRD):\n\n{context_core}")]
        )
        print("Running PRD Agent...")
        prd_document = await run_agent_and_get_output(
            agent=self.agents["prd"],
            app_name="prd_app",
            user_id=user_id,
            session_id=f"{base_session_id}-prd",
            new_message=prd_msg
        )
        with open("artifacts/02_prd.md", "w", encoding="utf-8") as f:
            f.write(prd_document)
        print("PRD document written to artifacts/02_prd.md")
        
        print("\n--- PHASE 3: Requirements & Use Cases ---")
        req_msg = types.Content(
            role="user",
            parts=[types.Part.from_text(text=f"Based on the following PRD, generate Technical Requirements and Use Cases:\n\n{prd_document}")]
        )
        print("Running Requirements Agent...")
        tech_specs = await run_agent_and_get_output(
            agent=self.agents["requirements"],
            app_name="requirements_app",
            user_id=user_id,
            session_id=f"{base_session_id}-requirements",
            new_message=req_msg
        )
        with open("artifacts/03_requirements.md", "w", encoding="utf-8") as f:
            f.write(tech_specs)
        print("Technical Specs written to artifacts/03_requirements.md")
        
        print("\n--- PHASE 4: User Stories ---")
        story_msg = types.Content(
            role="user",
            parts=[types.Part.from_text(text=f"Based on the following Technical Specs, generate Agile User Stories with Given-When-Then criteria:\n\n{tech_specs}")]
        )
        print("Running Story Agent...")
        user_stories = await run_agent_and_get_output(
            agent=self.agents["story"],
            app_name="story_app",
            user_id=user_id,
            session_id=f"{base_session_id}-stories",
            new_message=story_msg
        )
        with open("artifacts/04_user_stories.md", "w", encoding="utf-8") as f:
            f.write(user_stories)
        print("User Stories written to artifacts/04_user_stories.md")
        
        print("\n--- PHASE 5: UI Wireframes ---")
        wireframe_msg = types.Content(
            role="user",
            parts=[types.Part.from_text(text=f"Based on the following User Stories, generate UI Wireframe Specifications:\n\n{user_stories}")]
        )
        print("Running Wireframe Agent...")
        ui_wireframes = await run_agent_and_get_output(
            agent=self.agents["wireframe"],
            app_name="wireframe_app",
            user_id=user_id,
            session_id=f"{base_session_id}-wireframes",
            new_message=wireframe_msg
        )
        with open("artifacts/05_wireframes.md", "w", encoding="utf-8") as f:
            f.write(ui_wireframes)
        print("UI Wireframes written to artifacts/05_wireframes.md")
        
        print("\n--- PHASE 6: Core System Prompt Generation ---")
        compiler_input = f"""
Please compile the following upstream documents into the final Antigravity 2.0 System Prompt:

=== 1. PRODUCT REQUIREMENT DOCUMENT ===
{prd_document}

=== 2. TECHNICAL REQUIREMENTS & USE CASES ===
{tech_specs}

=== 3. AGILE USER STORIES ===
{user_stories}

=== 4. UI WIREFRAME LAYOUT SPECIFICATIONS ===
{ui_wireframes}
"""
        compiler_msg = types.Content(
            role="user",
            parts=[types.Part.from_text(text=compiler_input)]
        )
        print("Running Prompt Compiler Agent...")
        antigravity_system_prompt = await run_agent_and_get_output(
            agent=self.agents["compiler"],
            app_name="compiler_app",
            user_id=user_id,
            session_id=f"{base_session_id}-compiler",
            new_message=compiler_msg
        )
        with open("artifacts/06_system_prompt.md", "w", encoding="utf-8") as f:
            f.write(antigravity_system_prompt)
        print("Compiled System Prompt written to artifacts/06_system_prompt.md")
        
        return {
            "synthesis": context_core,
            "prd": prd_document,
            "requirements": tech_specs,
            "stories": user_stories,
            "wireframes": ui_wireframes,
            "prompt": antigravity_system_prompt
        }

async def main():
    # Initialize models
    pro_model = Gemini(model_name="gemini-2.5-pro")
    flash_model = Gemini(model_name="gemini-2.5-flash")
    
    # 1. Ingestion Agent
    ingestion_agent = LlmAgent(
        model=pro_model,
        name="Ingestion_Agent",
        description="Principal Multi-Modal Synthesizer",
        instruction="Ingest transcripts, architecture diagrams, and documents. Resolve ambiguities. Output a unified, structured domain semantic model."
    )
    
    # 2. PRD Agent
    prd_agent = LlmAgent(
        model=pro_model,
        name="PRD_Agent",
        description="Lead Product Architect",
        instruction="Transform the unified semantic model into a rigorous PRD. Define success metrics, scope boundaries, and cross-functional pillars."
    )
    
    # 3. Requirements Agent
    requirements_agent = LlmAgent(
        model=pro_model,
        name="Requirements_Agent",
        description="Staff Systems Engineer",
        instruction="Decompose the PRD into an atomic, numbered Technical Requirements Document and exhaustive end-to-end Use Cases."
    )
    
    # 4. Story Agent
    story_agent = LlmAgent(
        model=flash_model,
        name="Story_Agent",
        description="Agile Delivery Engine",
        instruction="Generate atomic User Stories from technical requirements. Every story must feature formal Given-When-Then acceptance criteria."
    )
    
    # 5. Wireframe Agent
    wireframe_agent = LlmAgent(
        model=pro_model,
        name="Wireframe_Agent",
        description="UX Spatial Interaction Designer",
        instruction="Synthesize user stories into structural layout specs. Output UI component hierarchies, data flows, and wireframe structural markdown."
    )
    
    # 6. Compiler Agent
    compiler_agent = LlmAgent(
        model=pro_model,
        name="Compiler_Agent",
        description="Meta-Prompt Architect",
        instruction="Compile upstream artifacts into a highly optimized, deterministic System Prompt for the Antigravity 2.0 runtime agent."
    )
    
    agents_portfolio = {
        "ingestion": ingestion_agent,
        "prd": prd_agent,
        "requirements": requirements_agent,
        "story": story_agent,
        "wireframe": wireframe_agent,
        "compiler": compiler_agent
    }
    
    harness = ProductPipelineHarness(agents_portfolio)
    
    user_id = "adk-user"
    base_session_id = f"session-{int(time.time())}"
    
    print("Starting Product Decomposition Pipeline Execution...")
    start_time = time.time()
    
    results = await harness.execute_pipeline(user_id=user_id, base_session_id=base_session_id)
    
    duration = time.time() - start_time
    print(f"\nPipeline execution completed successfully in {duration:.2f} seconds!")

if __name__ == "__main__":
    asyncio.run(main())
