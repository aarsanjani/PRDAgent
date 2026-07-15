import os
import time
import shutil
from fastapi import FastAPI, HTTPException, UploadFile, Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from typing import Optional

# Configure environment variables for Vertex AI Client initialization
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "True"
os.environ["GOOGLE_CLOUD_PROJECT"] = "arsanjani-genai"
os.environ["GOOGLE_CLOUD_LOCATION"] = "us-central1"

from google import genai
from google.genai import types
from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.runners import InMemoryRunner

app = FastAPI(title="Antigravity 2.0 Ingestion & Decomposer API")

# Ensure folders exist
os.makedirs("uploads", exist_ok=True)
os.makedirs("artifacts", exist_ok=True)

# Shared in-memory state representing the pipeline configuration
pipeline_steps = [
    {"id": "ingestion", "name": "Synthesize Ingestion", "status": "pending", "useMock": True, "output": None, "uploadedFiles": {}},
    {"id": "prd", "name": "PRD Generation", "status": "pending", "input": None, "output": None},
    {"id": "requirements", "name": "Requirements & Use Cases", "status": "pending", "input": None, "output": None},
    {"id": "story", "name": "User Stories", "status": "pending", "input": None, "output": None},
    {"id": "wireframe", "name": "UI Wireframes", "status": "pending", "input": None, "output": None},
    {"id": "compiler", "name": "Core System Prompt", "status": "pending", "input": None, "output": None}
]

def sync_state_with_files():
    """Reads existing files in artifacts/ directory and synchronizes pipeline state."""
    files_map = {
        "ingestion": ("artifacts/01_synthesis.md", None),
        "prd": ("artifacts/02_prd.md", "artifacts/01_synthesis.md"),
        "requirements": ("artifacts/03_requirements.md", "artifacts/02_prd.md"),
        "story": ("artifacts/04_user_stories.md", "artifacts/03_requirements.md"),
        "wireframe": ("artifacts/05_wireframes.md", "artifacts/04_user_stories.md"),
        "compiler": ("artifacts/06_system_prompt.md", None)
    }

    # Populate ingestion uploads if files exist
    ing_step = next(s for s in pipeline_steps if s["id"] == "ingestion")
    for ftype in ["transcript", "spec", "diagram"]:
        for ext in [".txt", ".md", ".jpg", ".png", ".jpeg", ".pdf"]:
            path = f"uploads/{ftype}{ext}"
            if os.path.exists(path):
                ing_step["uploadedFiles"][ftype] = os.path.basename(path)
                ing_step["useMock"] = False

    # Sync other steps
    for step in pipeline_steps:
        out_file, in_file = files_map[step["id"]]
        
        # Read output if exists
        if os.path.exists(out_file):
            with open(out_file, "r", encoding="utf-8") as f:
                step["output"] = f.read()
            step["status"] = "approved"  # Auto-approve existing artifacts for convenience
            
        # Read input if exists
        if in_file and os.path.exists(in_file):
            with open(in_file, "r", encoding="utf-8") as f:
                step["input"] = f.read()
        elif step["id"] == "compiler":
            # Compiler combined input
            docs = []
            for dep in ["prd", "requirements", "story", "wireframe"]:
                dep_step = next(s for s in pipeline_steps if s["id"] == dep)
                if dep_step["output"]:
                    docs.append(f"=== {dep.upper()} ===\n{dep_step['output']}")
            if docs:
                step["input"] = "\n\n".join(docs)

# Perform initial sync
sync_state_with_files()

# Load ADK Models & Agents
pro_model = Gemini(model_name="gemini-2.5-pro")
flash_model = Gemini(model_name="gemini-2.5-flash")

agents = {
    "ingestion": LlmAgent(
        model=pro_model,
        name="Ingestion_Agent",
        description="Principal Multi-Modal Synthesizer",
        instruction="Ingest transcripts, architecture diagrams, and documents. Resolve ambiguities. Output a unified, structured domain semantic model."
    ),
    "prd": LlmAgent(
        model=pro_model,
        name="PRD_Agent",
        description="Lead Product Architect",
        instruction="Transform the unified semantic model into a rigorous PRD. Define success metrics, scope boundaries, and cross-functional pillars."
    ),
    "requirements": LlmAgent(
        model=pro_model,
        name="Requirements_Agent",
        description="Staff Systems Engineer",
        instruction="Decompose the PRD into an atomic, numbered Technical Requirements Document and exhaustive end-to-end Use Cases."
    ),
    "story": LlmAgent(
        model=flash_model,
        name="Story_Agent",
        description="Agile Delivery Engine",
        instruction="Generate atomic User Stories from technical requirements. Every story must feature formal Given-When-Then acceptance criteria."
    ),
    "wireframe": LlmAgent(
        model=pro_model,
        name="Wireframe_Agent",
        description="UX Spatial Interaction Designer",
        instruction="Synthesize user stories into structural layout specs. Output UI component hierarchies, data flows, and wireframe structural markdown."
    ),
    "compiler": LlmAgent(
        model=pro_model,
        name="Compiler_Agent",
        description="Meta-Prompt Architect",
        instruction="Compile upstream artifacts into a highly optimized, deterministic System Prompt for the Antigravity 2.0 runtime agent."
    )
}

async def run_agent_helper(agent: LlmAgent, app_name: str, new_message: types.Content) -> str:
    user_id = "web-user"
    max_retries = 5
    backoff = 3.0
    
    for attempt in range(1, max_retries + 1):
        try:
            session_id = f"sess-{app_name}-{int(time.time())}-{attempt}"
            runner = InMemoryRunner(agent=agent, app_name="agents") # App name aligned to 'agents'
            await runner.session_service.create_session(
                app_name="agents",
                user_id=user_id,
                session_id=session_id
            )
            
            output_text = []
            async for event in runner.run_async(
                user_id=user_id,
                session_id=session_id,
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

# Routes
@app.get("/api/steps")
def get_steps():
    sync_state_with_files()
    return {"steps": pipeline_steps}

@app.get("/api/download/{step_id}")
def download_step(step_id: str):
    files_map = {
        "ingestion": "artifacts/01_synthesis.md",
        "prd": "artifacts/02_prd.md",
        "requirements": "artifacts/03_requirements.md",
        "story": "artifacts/04_user_stories.md",
        "wireframe": "artifacts/05_wireframes.md",
        "compiler": "artifacts/06_system_prompt.md"
    }
    if step_id not in files_map or not os.path.exists(files_map[step_id]):
        raise HTTPException(status_code=404, detail="Artifact file not found")
    
    filename = f"{step_id}_output.md"
    return FileResponse(files_map[step_id], media_type="text/markdown", filename=filename)

@app.post("/api/upload-file")
async def upload_file(file: UploadFile, file_type: str = Form(...)):
    if file_type not in ["transcript", "spec", "diagram"]:
        raise HTTPException(status_code=400, detail="Invalid file type")
        
    ext = os.path.splitext(file.filename)[1]
    save_path = f"uploads/{file_type}{ext}"
    
    # Remove older files of same type with different extension if any
    for existing in os.listdir("uploads"):
        if existing.startswith(file_type):
            os.remove(f"uploads/{existing}")
            
    with open(save_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # Update ingestion step uploaded state
    ing_step = next(s for s in pipeline_steps if s["id"] == "ingestion")
    ing_step["uploadedFiles"][file_type] = file.filename
    
    return {"filename": file.filename}

class RunStepRequest(BaseModel):
    step_id: str
    use_mock: bool

@app.post("/api/run-step")
async def run_step(req: RunStepRequest):
    step = next((s for s in pipeline_steps if s["id"] == req.step_id), None)
    if not step:
        raise HTTPException(status_code=404, detail="Step not found")
        
    step_id = req.step_id
    
    try:
        if step_id == "ingestion":
            parts = [
                types.Part.from_text(text="Analyze the following meeting transcript, legacy spec document, and system architecture diagram to produce the unified Structural Context Core model.")
            ]
            
            # Check inputs: check uploads directory; fall back to mock files individually
            t_files = [f for f in os.listdir("uploads") if f.startswith("transcript")]
            s_files = [f for f in os.listdir("uploads") if f.startswith("spec")]
            d_files = [f for f in os.listdir("uploads") if f.startswith("diagram")]
            
            transcript_path = f"uploads/{t_files[0]}" if t_files else "sample_inputs/meeting_transcript.txt"
            spec_path = f"uploads/{s_files[0]}" if s_files else "sample_inputs/antigravity_1.0_functional_spec.txt"
            diagram_path = f"uploads/{d_files[0]}" if d_files else "sample_inputs/antigravity_core_architecture.jpg"
                
            # Read and package transcript
            with open(transcript_path, "r", encoding="utf-8") as f:
                parts.append(types.Part.from_text(text=f"=== Ingested Transcript ===\n{f.read()}"))
                
            # Read and package spec (handle PDF vs text)
            _, spec_ext = os.path.splitext(spec_path.lower())
            if spec_ext == ".pdf":
                with open(spec_path, "rb") as f:
                    parts.append(types.Part.from_bytes(data=f.read(), mime_type="application/pdf"))
            else:
                with open(spec_path, "r", encoding="utf-8") as f:
                    parts.append(types.Part.from_text(text=f"=== Ingested Legacy Specification ===\n{f.read()}"))
                    
            # Read and package diagram
            _, diag_ext = os.path.splitext(diagram_path.lower())
            mime = "image/png" if diag_ext == ".png" else "image/jpeg"
            with open(diagram_path, "rb") as f:
                parts.append(types.Part.from_bytes(data=f.read(), mime_type=mime))
                
            msg = types.Content(role="user", parts=parts)
            out_content = await run_agent_helper(agents["ingestion"], "ingestion", msg)
            
            # Save artifact
            with open("artifacts/01_synthesis.md", "w", encoding="utf-8") as f:
                f.write(out_content)
                
        elif step_id == "prd":
            msg = types.Content(
                role="user",
                parts=[types.Part.from_text(text=f"Based on the following Structural Context Core, generate a detailed Product Requirement Document (PRD):\n\n{step['input']}")]
            )
            out_content = await run_agent_helper(agents["prd"], "prd", msg)
            with open("artifacts/02_prd.md", "w", encoding="utf-8") as f:
                f.write(out_content)
                
        elif step_id == "requirements":
            msg = types.Content(
                role="user",
                parts=[types.Part.from_text(text=f"Based on the following PRD, generate Technical Requirements and Use Cases:\n\n{step['input']}")]
            )
            out_content = await run_agent_helper(agents["requirements"], "requirements", msg)
            with open("artifacts/03_requirements.md", "w", encoding="utf-8") as f:
                f.write(out_content)
                
        elif step_id == "story":
            msg = types.Content(
                role="user",
                parts=[types.Part.from_text(text=f"Based on the following Technical Specs, generate Agile User Stories with Given-When-Then criteria:\n\n{step['input']}")]
            )
            out_content = await run_agent_helper(agents["story"], "story", msg)
            with open("artifacts/04_user_stories.md", "w", encoding="utf-8") as f:
                f.write(out_content)
                
        elif step_id == "wireframe":
            msg = types.Content(
                role="user",
                parts=[types.Part.from_text(text=f"Based on the following User Stories, generate UI Wireframe Specifications:\n\n{step['input']}")]
            )
            out_content = await run_agent_helper(agents["wireframe"], "wireframe", msg)
            with open("artifacts/05_wireframes.md", "w", encoding="utf-8") as f:
                f.write(out_content)
                
        elif step_id == "compiler":
            msg = types.Content(
                role="user",
                parts=[types.Part.from_text(text=step["input"])]
            )
            out_content = await run_agent_helper(agents["compiler"], "compiler", msg)
            with open("artifacts/06_system_prompt.md", "w", encoding="utf-8") as f:
                f.write(out_content)
                
        # Update state
        step["output"] = out_content
        step["status"] = "completed"
        
        # Propagate output to next step's input
        next_idx = pipeline_steps.index(step) + 1
        if next_idx < len(pipeline_steps):
            pipeline_steps[next_idx]["input"] = out_content
            
        return {"output": out_content}
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

class SaveContentRequest(BaseModel):
    step_id: str
    content_type: str # 'input' or 'output'
    content: str

@app.post("/api/save-step-content")
def save_step_content(req: SaveContentRequest):
    step = next((s for s in pipeline_steps if s["id"] == req.step_id), None)
    if not step:
        raise HTTPException(status_code=404, detail="Step not found")
        
    if req.content_type == "input":
        step["input"] = req.content
    elif req.content_type == "output":
        step["output"] = req.content
        # Write back to file
        files_map = {
            "ingestion": "artifacts/01_synthesis.md",
            "prd": "artifacts/02_prd.md",
            "requirements": "artifacts/03_requirements.md",
            "story": "artifacts/04_user_stories.md",
            "wireframe": "artifacts/05_wireframes.md",
            "compiler": "artifacts/06_system_prompt.md"
        }
        filepath = files_map[req.step_id]
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(req.content)
            
        # Update subsequent step inputs
        next_idx = pipeline_steps.index(step) + 1
        if next_idx < len(pipeline_steps):
            pipeline_steps[next_idx]["input"] = req.content
            
    return {"status": "success"}

class ApproveStepRequest(BaseModel):
    step_id: str

@app.post("/api/approve-step")
def approve_step(req: ApproveStepRequest):
    step = next((s for s in pipeline_steps if s["id"] == req.step_id), None)
    if not step:
        raise HTTPException(status_code=404, detail="Step not found")
        
    step["status"] = "approved"
    
    # Propagate output to next step input if not already done
    next_idx = pipeline_steps.index(step) + 1
    if next_idx < len(pipeline_steps) and step["output"]:
        pipeline_steps[next_idx]["input"] = step["output"]
        
    return {"status": "success"}

@app.post("/api/reset")
def reset_pipeline():
    # Remove files in uploads and artifacts
    for f in os.listdir("uploads"):
        os.remove(f"uploads/{f}")
    for f in os.listdir("artifacts"):
        os.remove(f"artifacts/{f}")
        
    # Reset in-memory state
    for step in pipeline_steps:
        step["status"] = "pending"
        step["output"] = None
        if "input" in step:
            step["input"] = None
        if "uploadedFiles" in step:
            step["uploadedFiles"] = {}
            step["useMock"] = True
            
    return {"status": "success"}

# Serve static files
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def get_index():
    return FileResponse("static/index.html")
