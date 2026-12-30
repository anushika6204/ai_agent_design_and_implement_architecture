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
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>AI Agent Architecture Assessment</title>
  <style>
    body{font-family:system-ui,sans-serif;max-width:960px;margin:40px auto;padding:0 18px;color:#182230;background:#f7f8fa}
    h1{margin-bottom:8px}p{color:#526071}textarea{box-sizing:border-box;width:100%;min-height:390px;padding:14px;border:1px solid #cbd3dc;border-radius:8px;font:13px ui-monospace,monospace;background:white}
    button{margin-top:12px;padding:11px 18px;border:0;border-radius:7px;background:#175cd3;color:white;font-weight:600;cursor:pointer}
    pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#101828;color:#e6edf5;padding:16px;border-radius:8px;min-height:30px}
    .panel{background:white;border:1px solid #e1e6ed;border-radius:10px;padding:20px;margin-top:20px}
    .muted{font-size:13px;color:#667085}
  </style>
</head>
<body>
  <h1>AI Agent Architecture Assessment</h1>
  <p>Submit an assessment request using the existing deterministic assessment engine.</p>
  <section class="panel">
    <form method="post" action="/assess">
      <label for="payload"><strong>Assessment input (JSON)</strong></label>
      <textarea id="payload" name="payload" spellcheck="false">{{ payload }}</textarea>
      <button type="submit">Run assessment</button>
    </form>
    <p class="muted">Input is processed by the project's existing authorization, evidence validation, policy and scoring logic.</p>
  </section>
  {% if result is not none %}
  <section class="panel"><h2>Assessment result</h2><pre>{{ result }}</pre></section>
  {% endif %}
  {% if error %}<section class="panel"><h2>Input error</h2><pre>{{ error }}</pre></section>{% endif %}
</body>
</html>"""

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
    return json.dumps(json.loads(sample.read_text(encoding="utf-8")), indent=2)

@app.get("/healthz")
def healthz():
    return jsonify({"status": "ok"})

@app.get("/")
def index():
    return render_template_string(PAGE, payload=_sample_payload(), result=None, error=None)

@app.post("/assess")
def run_assessment():
    if request.is_json:
        data = request.get_json(silent=False)
        try:
            result = _assess_payload(data)
            return jsonify(result)
        except (KeyError, TypeError, ValueError) as exc:
            return jsonify({"error": str(exc)}), 400

    payload = request.form.get("payload", "")
    try:
        data = json.loads(payload)
        result = _assess_payload(data)
        return render_template_string(
            PAGE, payload=json.dumps(data, indent=2),
            result=json.dumps(result, indent=2), error=None
        )
    except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        return render_template_string(
            PAGE, payload=payload, result=None, error=str(exc)
        ), 400

@app.errorhandler(413)
def payload_too_large(_error):
    return jsonify({"error": "Request body exceeds the 1 MB limit."}), 413
