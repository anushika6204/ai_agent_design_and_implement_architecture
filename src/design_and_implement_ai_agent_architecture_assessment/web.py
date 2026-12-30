from __future__ import annotations

import json
from dataclasses import asdict
from enum import Enum
from pathlib import Path

from flask import Flask, jsonify, render_template_string, request

from .contract import Actor, AssessmentRequest, Evidence, Finding, Severity
from .core import assess

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Agent Architecture | Readiness Dashboard</title>
<style>
:root{--bg:#f4f6fb;--ink:#172033;--muted:#667085;--line:#e5e9f2;--blue:#375dfb;--green:#138a62;--red:#c4324a;--card:#fff}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif}
.shell{max-width:1220px;margin:auto;padding:30px 24px 56px}.top{display:flex;align-items:center;justify-content:space-between;gap:18px;margin-bottom:28px}
.brand{display:flex;align-items:center;gap:12px}.mark{width:42px;height:42px;border-radius:13px;background:#172b65;color:#fff;display:grid;place-items:center;font-weight:800;font-size:18px}
h1{font-size:23px;margin:0;letter-spacing:-.5px}.sub{color:var(--muted);margin:3px 0 0}.pill{border:1px solid #cdd7ff;color:#304bc1;background:#eef1ff;padding:7px 12px;border-radius:30px;font-size:12px;font-weight:700}
.hero{background:linear-gradient(115deg,#152b67,#2849a5 68%,#4968d5);color:white;border-radius:18px;padding:25px 28px;display:flex;justify-content:space-between;align-items:center;gap:20px;box-shadow:0 12px 30px #1d34751c}
.hero h2{font-size:21px;margin:0 0 5px}.hero p{color:#dce5ff;margin:0;max-width:660px}.hero .hint{font-size:12px;color:#dce5ff;margin-top:14px}
button{border:0;border-radius:9px;padding:11px 16px;background:var(--blue);color:white;font-weight:700;cursor:pointer;transition:.15s}button:hover{filter:brightness(.94);transform:translateY(-1px)}button:disabled{opacity:.55;cursor:wait;transform:none}
button.secondary{background:#edf1ff;color:#304bc1;border:1px solid #dbe2ff}.hero button{background:#fff;color:#1c347b;white-space:nowrap}
.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin:18px 0}.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px;box-shadow:0 3px 10px #1d2b4d08}
.metric-label{font-size:12px;color:var(--muted);font-weight:650}.metric-value{font-size:25px;font-weight:800;letter-spacing:-.6px;margin-top:7px}.metric-note{font-size:12px;color:var(--muted);margin-top:3px}
.content{display:grid;grid-template-columns:1.15fr .85fr;gap:16px}.section-head{display:flex;align-items:center;justify-content:space-between;margin-bottom:15px}.section-head h3{font-size:15px;margin:0}.section-head span{font-size:12px;color:var(--muted)}
.score-row{display:flex;align-items:center;gap:22px}.gauge{--score:0;width:116px;height:116px;border-radius:50%;background:conic-gradient(var(--blue) calc(var(--score)*1%),#e9edf5 0);display:grid;place-items:center;flex:none}.gauge:before{content:"";width:88px;height:88px;background:#fff;border-radius:50%;grid-area:1/1}.gauge strong{grid-area:1/1;z-index:1;font-size:25px}.score-copy strong{font-size:15px}.score-copy p{color:var(--muted);font-size:12px;margin:5px 0}
.surfaces{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:9px}.surface{padding:10px 11px;border:1px solid var(--line);border-radius:9px;display:flex;align-items:center;gap:8px;font-size:12px;font-weight:650}.dot{width:8px;height:8px;border-radius:50%;background:#18a779;flex:none}.surface.missing .dot{background:#d78b22}
.finding{border:1px solid var(--line);border-radius:10px;padding:12px;margin-top:9px}.finding-top{display:flex;justify-content:space-between;gap:10px;font-weight:700}.severity{font-size:10px;text-transform:uppercase;letter-spacing:.5px;padding:3px 7px;border-radius:20px;background:#fff1df;color:#9b5a0a;height:max-content}.severity.critical,.severity.high{background:#ffeaed;color:#ae263c}.finding p{margin:6px 0 0;color:var(--muted);font-size:12px}
.editor{margin-top:16px}.editor summary{cursor:pointer;font-weight:700;color:#344054}.editor textarea{width:100%;min-height:250px;margin-top:13px;padding:13px;border:1px solid #d6dce8;border-radius:10px;font:12px/1.5 ui-monospace,monospace;resize:vertical;color:#253047;background:#fbfcff}
.actions{display:flex;align-items:center;gap:9px;flex-wrap:wrap}.file{font-size:12px;color:var(--muted)}.message{font-size:12px;color:var(--red);min-height:18px;margin-top:9px}.next{background:#f1f5ff;border:1px solid #dce5ff;border-radius:10px;padding:12px;margin-top:14px;color:#344b91;font-size:12px}
.empty{color:var(--muted);font-size:12px;padding:12px 0}.footer{text-align:center;color:#98a2b3;font-size:11px;margin-top:24px}
@media(max-width:850px){.grid{grid-template-columns:repeat(2,1fr)}.content{grid-template-columns:1fr}.hero{align-items:flex-start;flex-direction:column}}
@media(max-width:520px){.shell{padding:18px 13px 40px}.top{align-items:flex-start}.pill{display:none}.grid{gap:9px}.card{padding:14px}.surfaces{grid-template-columns:repeat(2,1fr)}.score-row{gap:14px}.gauge{width:96px;height:96px}.gauge:before{width:72px;height:72px}}
</style></head>
<body><main class="shell">
<header class="top"><div class="brand"><div class="mark">A</div><div><h1>Agent Architecture</h1><p class="sub">Readiness & governance dashboard</p></div></div><div class="pill">DETERMINISTIC ASSESSMENT</div></header>
<section class="hero"><div><h2>Architecture readiness overview</h2><p>Evaluate evidence, policy controls and critical findings across your multi-agent architecture.</p><div class="hint">Assessment engine: existing project implementation · No model API key required</div></div><button id="runTop" onclick="runAssessment()">▶ &nbsp;Run assessment</button></section>
<section class="grid">
<div class="card"><div class="metric-label">READINESS SCORE</div><div class="metric-value" id="scoreMetric">—</div><div class="metric-note">Out of 100</div></div>
<div class="card"><div class="metric-label">ASSESSMENT STATUS</div><div class="metric-value" id="statusMetric">Waiting</div><div class="metric-note">Latest execution</div></div>
<div class="card"><div class="metric-label">FINDINGS</div><div class="metric-value" id="findingMetric">—</div><div class="metric-note">Submitted findings</div></div>
<div class="card"><div class="metric-label">EVIDENCE ITEMS</div><div class="metric-value" id="evidenceMetric">—</div><div class="metric-note">Evidence records</div></div>
</section>
<section class="content">
<div class="card"><div class="section-head"><h3>Readiness result</h3><span id="correlation">No run yet</span></div>
<div class="score-row"><div class="gauge" id="gauge"><strong id="scoreGauge">—</strong></div><div class="score-copy"><strong id="resultTitle">Run an assessment to begin</strong><p id="resultDesc">Your score and release decision will appear here.</p></div></div>
<div class="next" id="nextAction">Load the sample or upload your own assessment JSON, then run the assessment.</div>
</div>
<div class="card"><div class="section-head"><h3>Finding overview</h3><span id="releaseBadge">Not evaluated</span></div><div id="findings"><div class="empty">Finding details will appear after execution.</div></div></div>
</section>
<section class="card" style="margin-top:16px"><div class="section-head"><h3>Architecture surfaces</h3><span id="surfaceCount">0 / 9 assessed</span></div><div class="surfaces" id="surfaces"></div></section>
<section class="card editor"><div class="section-head"><h3>Assessment input</h3><span>JSON · max 1 MB</span></div>
<div class="actions"><button class="secondary" onclick="loadSample()">Load sample input</button><label class="file">Upload JSON <input id="fileInput" type="file" accept=".json,application/json"></label><button onclick="runAssessment()" id="runButton">Run assessment</button></div>
<details><summary>Edit raw JSON input</summary><textarea id="payload" spellcheck="false"></textarea></details><div class="message" id="message" role="alert"></div>
</section><div class="footer">AI Agent Architecture Assessment · Interactive dashboard · Powered by your existing assessment engine</div>
</main>
<script>
const REQUIRED=["brain","memory","planning","tools","actions","reasoning","communication","deployment","monitoring"];
const $=id=>document.getElementById(id);
let latestInput=null;
function showMessage(message){$("message").textContent=message||""}
function renderSurfaces(list=[]){const selected=new Set(list);$("surfaces").innerHTML=REQUIRED.map(name=>'<div class="surface '+(selected.has(name)?"":"missing")+'"><span class="dot"></span>'+name[0].toUpperCase()+name.slice(1)+'</div>').join("");$("surfaceCount").textContent=selected.size+" / 9 assessed"}
function renderFindings(items=[]){if(!items.length){$("findings").innerHTML='<div class="empty">No findings were submitted.</div>';return} $("findings").innerHTML=items.map(f=>'<div class="finding"><div class="finding-top"><span>'+escapeHtml(f.title||f.finding_id||"Untitled finding")+'</span><span class="severity '+escapeHtml(f.severity||"medium")+'">'+escapeHtml(f.severity||"unknown")+'</span></div><p>'+escapeHtml(f.recommendation||f.impact||"No recommendation supplied.")+'</p></div>').join("")}
function escapeHtml(value){return String(value).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}
function renderResult(result,input){const score=Number(result.readiness_score??0);$("scoreMetric").textContent=score;$("scoreGauge").textContent=score;$("gauge").style.setProperty("--score",Math.max(0,Math.min(100,score)));$("statusMetric").textContent=result.status||"Unknown";$("findingMetric").textContent=result.finding_count??0;$("evidenceMetric").textContent=input.evidence?.length??0;$("correlation").textContent=result.correlation_id||"Assessment complete";$("resultTitle").textContent=result.release_blocked?"Release blocked":(result.status==="completed"?"Assessment completed":"Assessment "+(result.status||"finished"));$("resultDesc").textContent=result.release_blocked?"A critical finding prevents release.":"Readiness score: "+score+" / 100.";$("nextAction").textContent=result.next_action||"Review the assessment result and findings.";$("releaseBadge").textContent=result.release_blocked?"RELEASE BLOCKED":"RELEASE NOT BLOCKED";$("releaseBadge").style.color=result.release_blocked?"#b42338":"#138a62";renderSurfaces(result.assessed_surfaces||input.surfaces||[]);renderFindings(input.findings||[])}
async function loadSample(){showMessage("");try{const r=await fetch("/api/sample");if(!r.ok)throw new Error("Could not load sample input");const data=await r.json();$("payload").value=JSON.stringify(data,null,2);showMessage("Sample assessment loaded. Select Run assessment to execute it.")}catch(e){showMessage(e.message)}}
async function runAssessment(){const button=$("runButton");button.disabled=true;$("runTop").disabled=true;showMessage("Running assessment…");try{const input=JSON.parse($("payload").value);const response=await fetch("/assess",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(input)});const result=await response.json();if(!response.ok)throw new Error(result.error||"Assessment failed");latestInput=input;renderResult(result,input);showMessage("Assessment completed successfully.")}catch(e){showMessage("Unable to run assessment: "+e.message)}finally{button.disabled=false;$("runTop").disabled=false}}
$("fileInput").addEventListener("change",async event=>{const file=event.target.files[0];if(!file)return;try{$("payload").value=await file.text();JSON.parse($("payload").value);showMessage("Loaded "+file.name+". Run the assessment when ready.")}catch(e){showMessage("Invalid JSON file: "+e.message)}});
loadSample();
</script></body></html>"""

def _jsonable(value):
    if isinstance(value, Enum):
        return value.value
    if hasattr(value, "__dataclass_fields__"):
        return {key: _jsonable(item) for key, item in asdict(value).items()}
    if isinstance(value, (tuple, list)):
        return [_jsonable(item) for item in value]
    if isinstance(value, dict):
        return {key: _jsonable(item) for key, item in value.items()}
    return value

def _assess_payload(data: dict):
    actor = Actor(
        data["actor"]["actor_id"],
        data["actor"]["role"],
        frozenset(data["actor"]["scopes"]),
    )
    evidence = tuple(Evidence(**item) for item in data["evidence"])
    findings = tuple(
        Finding(**{**item, "severity": Severity(item["severity"])})
        for item in data["findings"]
    )
    assessment = AssessmentRequest(
        data["correlation_id"],
        actor,
        tuple(data["surfaces"]),
        findings,
        evidence,
        data["evaluated_at"],
        data.get("requested_steps", 1),
        data.get("requested_tool_calls", 0),
    )
    return _jsonable(assess(assessment))

def _sample_payload():
    sample = Path(__file__).resolve().parents[2] / "examples" / "assessment.json"
    if not sample.exists():
        sample = Path.cwd() / "examples" / "assessment.json"
    return json.loads(sample.read_text(encoding="utf-8"))

@app.get("/healthz")
def healthz():
    return jsonify({"status": "ok"})

@app.get("/")
def index():
    return render_template_string(PAGE)

@app.get("/api/sample")
def sample():
    return jsonify(_sample_payload())

@app.post("/assess")
def run_assessment():
    try:
        data = request.get_json(silent=False)
        if not isinstance(data, dict):
            return jsonify({"error": "Assessment input must be a JSON object."}), 400
        return jsonify(_assess_payload(data))
    except (KeyError, TypeError, ValueError) as exc:
        return jsonify({"error": str(exc)}), 400

@app.errorhandler(413)
def payload_too_large(_error):
    return jsonify({"error": "Request body exceeds the 1 MB limit."}), 413
