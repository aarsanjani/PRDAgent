let steps = [
  { id: 'ingestion', name: 'Synthesize Ingestion', status: 'pending', useMock: true, output: null },
  { id: 'prd', name: 'PRD Generation', status: 'pending', input: null, output: null },
  { id: 'requirements', name: 'Requirements & Use Cases', status: 'pending', input: null, output: null },
  { id: 'story', name: 'User Stories', status: 'pending', input: null, output: null },
  { id: 'wireframe', name: 'UI Wireframes', status: 'pending', input: null, output: null },
  { id: 'compiler', name: 'Core System Prompt', status: 'pending', input: null, output: null }
];

let currentStepId = 'ingestion';

// DOM elements
const pipelineFlow = document.getElementById('pipeline-flow');
const headerStepTitle = document.getElementById('header-step-title');
const btnRunAgent = document.getElementById('btn-run-agent');
const inputOptions = document.getElementById('input-options');
const inputSectionBody = document.getElementById('input-section-body');
const outputActions = document.getElementById('output-actions');
const outputDisplayArea = document.getElementById('output-display-area');

// Fetch and load initial pipeline status
async function loadPipelineStatus() {
  try {
    const res = await fetch('/api/steps');
    const data = await res.json();
    steps = data.steps;
    renderPipelineFlow();
    selectStep(currentStepId);
  } catch (err) {
    console.error('Error loading pipeline status:', err);
  }
}

// Render the sidebar steps flow
function renderPipelineFlow() {
  pipelineFlow.innerHTML = '';
  steps.forEach((step, idx) => {
    const stepEl = document.createElement('div');
    stepEl.className = `pipeline-step ${step.id === currentStepId ? 'active' : ''} ${step.status}`;
    stepEl.onclick = () => selectStep(step.id);
    
    let icon = idx + 1;
    if (step.status === 'completed' || step.status === 'approved') {
      icon = '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>';
    }
    
    stepEl.innerHTML = `
      <div class="step-indicator">${icon}</div>
      <div class="step-info">
        <div class="step-name">${step.name}</div>
        <div class="step-status">${step.status}</div>
      </div>
    `;
    pipelineFlow.appendChild(stepEl);
  });
}

// Select a step to view details
function selectStep(stepId) {
  currentStepId = stepId;
  const stepIndex = steps.findIndex(s => s.id === stepId);
  const step = steps[stepIndex];
  
  // Highlight active step in list
  document.querySelectorAll('.pipeline-step').forEach((el, idx) => {
    if (steps[idx].id === stepId) {
      el.classList.add('active');
    } else {
      el.classList.remove('active');
    }
  });

  headerStepTitle.textContent = step.name;
  
  // Determine if agent can run
  // An agent can run if:
  // - It's the ingestion step
  // - Or the previous step is 'completed' or 'approved'
  let canRun = false;
  if (step.id === 'ingestion') {
    canRun = true;
  } else {
    const prevStep = steps[stepIndex - 1];
    if (prevStep && (prevStep.status === 'completed' || prevStep.status === 'approved')) {
      canRun = true;
    }
  }
  btnRunAgent.disabled = !canRun;

  renderInputs(step);
  renderOutputs(step);
}

// Render Left Panel: Inputs
function renderInputs(step) {
  inputOptions.innerHTML = '';
  inputSectionBody.innerHTML = '';

  if (step.id === 'ingestion') {
    const transcriptName = (step.uploadedFiles && step.uploadedFiles.transcript) || 'meeting_transcript.txt (Default Mock)';
    const specName = (step.uploadedFiles && step.uploadedFiles.spec) || 'antigravity_1.0_functional_spec.txt (Default Mock)';
    const diagramName = (step.uploadedFiles && step.uploadedFiles.diagram) || 'antigravity_core_architecture.jpg (Default Mock)';
 
    inputSectionBody.innerHTML = `
      <div class="form-group">
        <label>Meeting Transcript (.txt, .md)</label>
        <div style="display: flex; gap: 8px; align-items: center;">
          <div style="flex-grow: 1; font-size: 0.85rem; color: var(--text-secondary); background: rgba(255,255,255,0.02); border: 1px solid var(--glass-border); padding: 12px; border-radius: 8px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">
            <strong>Active:</strong> ${transcriptName}
          </div>
          <label class="btn-secondary" style="padding: 10px 16px; font-size: 0.85rem; cursor: pointer; margin: 0; display: flex; align-items: center; gap: 6px;">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
            Upload
            <input type="file" accept=".txt,.md" style="display: none;" onchange="uploadIngestionFile(this, 'transcript')">
          </label>
        </div>
      </div>
      <div class="form-group">
        <label>Legacy Specification (.txt, .md, .pdf)</label>
        <div style="display: flex; gap: 8px; align-items: center;">
          <div style="flex-grow: 1; font-size: 0.85rem; color: var(--text-secondary); background: rgba(255,255,255,0.02); border: 1px solid var(--glass-border); padding: 12px; border-radius: 8px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">
            <strong>Active:</strong> ${specName}
          </div>
          <label class="btn-secondary" style="padding: 10px 16px; font-size: 0.85rem; cursor: pointer; margin: 0; display: flex; align-items: center; gap: 6px;">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
            Upload
            <input type="file" accept=".txt,.md,.pdf" style="display: none;" onchange="uploadIngestionFile(this, 'spec')">
          </label>
        </div>
      </div>
      <div class="form-group">
        <label>Architecture Diagram (.jpg, .png)</label>
        <div style="display: flex; gap: 8px; align-items: center;">
          <div style="flex-grow: 1; font-size: 0.85rem; color: var(--text-secondary); background: rgba(255,255,255,0.02); border: 1px solid var(--glass-border); padding: 12px; border-radius: 8px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">
            <strong>Active:</strong> ${diagramName}
          </div>
          <label class="btn-secondary" style="padding: 10px 16px; font-size: 0.85rem; cursor: pointer; margin: 0; display: flex; align-items: center; gap: 6px;">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
            Upload
            <input type="file" accept="image/*" style="display: none;" onchange="uploadIngestionFile(this, 'diagram')">
          </label>
        </div>
      </div>
    `;
  } else {
    // Other steps show the input document from previous step
    inputOptions.innerHTML = `
      <div style="display: flex; gap: 8px; align-items: center;">
        <label class="btn-secondary" style="padding: 6px 12px; font-size: 0.8rem; cursor: pointer; margin: 0; display: flex; align-items: center; gap: 6px;">
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
          Upload Doc
          <input type="file" accept=".txt,.md" style="display: none;" onchange="handleInputFileUpload(this)">
        </label>
        <button class="btn-secondary" style="padding: 6px 12px; font-size: 0.8rem;" onclick="saveInputContent()">Save Edits</button>
      </div>
    `;

    inputSectionBody.innerHTML = `
      <div class="form-group" style="height: 100%;">
        <label>Input Document for ${step.name}</label>
        <textarea id="step-input-editor" placeholder="Input document will load automatically from the previous step's output...">${step.input || ''}</textarea>
      </div>
    `;
  }
}

// Render Right Panel: Outputs
function renderOutputs(step) {
  outputActions.innerHTML = '';
  outputDisplayArea.innerHTML = '';

  if (step.status === 'running') {
    outputDisplayArea.innerHTML = `
      <div class="spinner-container">
        <div class="spinner"></div>
        <div class="loading-text">Agent is processing and composing documents...</div>
      </div>
    `;
    return;
  }

  if (step.output) {
    // Show outputs and approval options
    outputDisplayArea.innerHTML = `
      <div class="output-display">
        ${marked.parse(step.output)}
      </div>
    `;

    const downloadBtn = `
      <button class="btn-secondary" style="padding: 6px 12px; font-size: 0.8rem; display: flex; align-items: center; gap: 6px;" onclick="downloadOutputContent()">
        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
        Download
      </button>
    `;

    if (step.status === 'completed') {
      outputActions.innerHTML = `
        <div style="display: flex; gap: 8px; align-items: center;">
          ${downloadBtn}
          <button class="btn-secondary" style="padding: 6px 12px; font-size: 0.8rem;" onclick="editOutputContent()">Edit</button>
          <label class="btn-secondary" style="padding: 6px 12px; font-size: 0.8rem; cursor: pointer; margin: 0; display: flex; align-items: center; gap: 6px;">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
            Replace Output
            <input type="file" accept=".txt,.md" style="display: none;" onchange="handleOutputFileUpload(this)">
          </label>
          <button class="btn-primary" style="padding: 6px 12px; font-size: 0.8rem; background: var(--accent-cyan); box-shadow: 0 4px 15px var(--glow-cyan);" onclick="approveStep()">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>
            Approve
          </button>
        </div>
      `;
    } else if (step.status === 'approved') {
      outputActions.innerHTML = `
        <div style="display: flex; gap: 12px; align-items: center;">
          ${downloadBtn}
          <div style="color: var(--accent-cyan); font-weight: 600; display: flex; align-items: center; gap: 6px; font-size: 0.85rem;">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>
            Approved
          </div>
        </div>
      `;
    }
  } else {
    outputDisplayArea.textContent = 'No output generated yet. Configure inputs and click "Run Agent" to execute.';
    outputActions.innerHTML = `
      <label class="btn-secondary" style="padding: 6px 12px; font-size: 0.8rem; cursor: pointer; margin: 0; display: flex; align-items: center; gap: 6px;">
        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
        Upload Custom Output
        <input type="file" accept=".txt,.md" style="display: none;" onchange="handleOutputFileUpload(this)">
      </label>
    `;
  }
}



async function uploadIngestionFile(inputEl, fileType) {
  const file = inputEl.files[0];
  if (!file) return;

  const formData = new FormData();
  formData.append('file', file);
  formData.append('file_type', fileType);

  try {
    const res = await fetch('/api/upload-file', {
      method: 'POST',
      body: formData
    });
    const data = await res.json();
    
    // Track file in state
    const step = steps.find(s => s.id === 'ingestion');
    if (!step.uploadedFiles) step.uploadedFiles = {};
    step.uploadedFiles[fileType] = data.filename;
    
    // Re-render inputs to show active filename
    renderInputs(step);
  } catch (err) {
    console.error('Upload failed:', err);
    alert('Upload failed: ' + err.message);
  }
}

// Run step agent
async function runStepAgent() {
  const step = steps.find(s => s.id === currentStepId);
  step.status = 'running';
  renderPipelineFlow();
  renderOutputs(step);

  try {
    const res = await fetch('/api/run-step', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        step_id: currentStepId,
        use_mock: step.useMock || false
      })
    });
    
    if (!res.ok) {
      const errData = await res.json();
      throw new Error(errData.detail || 'Failed to run step');
    }
    
    const data = await res.json();
    
    // Update step data
    step.status = 'completed';
    step.output = data.output;
    
    // Update subsequent step inputs if available
    const nextIdx = steps.findIndex(s => s.id === currentStepId) + 1;
    if (nextIdx < steps.length) {
      steps[nextIdx].input = data.output;
    }
    
    renderPipelineFlow();
    selectStep(currentStepId);
  } catch (err) {
    console.error(err);
    step.status = 'pending';
    step.output = `Error during execution: ${err.message}`;
    renderPipelineFlow();
    selectStep(currentStepId);
  }
}

// Approve step output
async function approveStep() {
  const stepIndex = steps.findIndex(s => s.id === currentStepId);
  const step = steps[stepIndex];
  
  try {
    const res = await fetch('/api/approve-step', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ step_id: currentStepId })
    });
    
    if (res.ok) {
      step.status = 'approved';
      renderPipelineFlow();
      selectStep(currentStepId);
      
      // Auto select next step
      if (stepIndex + 1 < steps.length) {
        selectStep(steps[stepIndex + 1].id);
      }
    }
  } catch (err) {
    console.error('Error approving step:', err);
  }
}

// Save input editor modifications
async function saveInputContent() {
  const editor = document.getElementById('step-input-editor');
  if (!editor) return;
  
  const step = steps.find(s => s.id === currentStepId);
  step.input = editor.value;
  
  try {
    await fetch('/api/save-step-content', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        step_id: currentStepId,
        content_type: 'input',
        content: editor.value
      })
    });
    alert('Input content saved successfully!');
  } catch (err) {
    console.error('Error saving input content:', err);
  }
}

// Edit output content inline
function editOutputContent() {
  const step = steps.find(s => s.id === currentStepId);
  
  outputDisplayArea.innerHTML = `
    <div class="form-group" style="height: 100%;">
      <label>Edit Output Content</label>
      <textarea id="step-output-editor" style="height: 450px;">${step.output}</textarea>
      <div style="display: flex; gap: 12px; margin-top: 12px;">
        <button class="btn-primary" onclick="saveOutputContent()">Save Output</button>
        <button class="btn-secondary" onclick="selectStep(currentStepId)">Cancel</button>
      </div>
    </div>
  `;
}

// Save edited output
async function saveOutputContent() {
  const editor = document.getElementById('step-output-editor');
  if (!editor) return;
  
  const step = steps.find(s => s.id === currentStepId);
  step.output = editor.value;
  
  try {
    const res = await fetch('/api/save-step-content', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        step_id: currentStepId,
        content_type: 'output',
        content: editor.value
      })
    });
    
    if (res.ok) {
      // Update subsequent step inputs
      const nextIdx = steps.findIndex(s => s.id === currentStepId) + 1;
      if (nextIdx < steps.length) {
        steps[nextIdx].input = editor.value;
      }
      selectStep(currentStepId);
    }
  } catch (err) {
    console.error('Error saving output content:', err);
  }
}

// Reset Pipeline state
async function resetPipeline() {
  if (!confirm('Are you sure you want to reset all steps and clear generated documents?')) return;
  
  try {
    const res = await fetch('/api/reset', { method: 'POST' });
    if (res.ok) {
      currentStepId = 'ingestion';
      loadPipelineStatus();
    }
  } catch (err) {
    console.error('Error resetting pipeline:', err);
  }
}

// Upload input file from user machine to editor context
function handleInputFileUpload(inputEl) {
  const file = inputEl.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = function(e) {
    const text = e.target.result;
    const editor = document.getElementById('step-input-editor');
    if (editor) {
      editor.value = text;
    }
    const step = steps.find(s => s.id === currentStepId);
    step.input = text;
  };
  reader.readAsText(file);
}

// Upload output file from user machine replacing agent outputs
function handleOutputFileUpload(inputEl) {
  const file = inputEl.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = async function(e) {
    const text = e.target.result;
    const step = steps.find(s => s.id === currentStepId);
    step.output = text;
    step.status = 'completed';
    
    // Save output content to backend
    await fetch('/api/save-step-content', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        step_id: currentStepId,
        content_type: 'output',
        content: text
      })
    });
    
    // Propagate output to next step input
    const nextIdx = steps.findIndex(s => s.id === currentStepId) + 1;
    if (nextIdx < steps.length) {
      steps[nextIdx].input = text;
    }
    
    renderPipelineFlow();
    selectStep(currentStepId);
  };
  reader.readAsText(file);
}

// Trigger client-side markdown download for the current stage
function downloadOutputContent() {
  const step = steps.find(s => s.id === currentStepId);
  if (!step || !step.output) {
    window.location.href = `/api/download/${currentStepId}`;
    return;
  }
  const blob = new Blob([step.output], { type: 'text/markdown;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `${step.id}_output.md`;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  setTimeout(() => URL.revokeObjectURL(url), 5000);
}

// Initialize application on load
window.onload = loadPipelineStatus;
