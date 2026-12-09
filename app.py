import os
import base64
import uuid
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 40 * 1024 * 1024

GITHUB_API = "https://api.github.com"
REPO = os.getenv("GITHUB_REPO", "hiihoo33-create/ALPHA-APK-Builder")
WORKFLOW_FILE = os.getenv("GITHUB_WORKFLOW", "blank.yml")
BRANCH = os.getenv("GITHUB_BRANCH", "main")
# The existing GitHub Actions workflow expects this exact ZIP filename.
ZIP_PATH = os.getenv(
    "GITHUB_ZIP_PATH",
    "ALPHA_APK_Builder_v2_Full_Package(1).zip"
)

def github_headers():
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("GITHUB_TOKEN is not configured on Render")
    return {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }

def check_api_key():
    expected = os.getenv("API_KEY")
    supplied = request.headers.get("X-API-Key", "")
    return bool(expected) and supplied == expected

@app.get("/")
def index():
    return jsonify({
        "service": "ALPHA APK Builder backend",
        "status": "online",
        "health": "/health"
    })

@app.get("/health")
def health():
    return jsonify({"ok": True, "service": "ALPHA APK Builder backend"})

@app.post("/api/build")
def build():
    if not check_api_key():
        return jsonify({"error": "Unauthorized: configure and send X-API-Key"}), 401

    uploaded = request.files.get("project")
    if uploaded is None or not uploaded.filename:
        return jsonify({"error": "Upload a ZIP file using form field 'project'"}), 400

    if not uploaded.filename.lower().endswith(".zip"):
        return jsonify({"error": "Only .zip project files are accepted"}), 400

    data = uploaded.read()
    if not data:
        return jsonify({"error": "The uploaded ZIP is empty"}), 400

    headers = github_headers()
    contents_url = f"{GITHUB_API}/repos/{REPO}/contents/{ZIP_PATH}"

    try:
        # Get the current SHA when the ZIP already exists, so it can be updated.
        current = requests.get(
            contents_url,
            headers=headers,
            params={"ref": BRANCH},
            timeout=30
        )
        if current.status_code == 200:
            sha = current.json().get("sha")
        elif current.status_code == 404:
            sha = None
        else:
            return jsonify({
                "error": "Could not inspect ZIP destination in GitHub",
                "details": current.text[:1000]
            }), 502

        payload = {
            "message": "Upload Android project for ALPHA APK build",
            "content": base64.b64encode(data).decode("ascii"),
            "branch": BRANCH,
        }
        if sha:
            payload["sha"] = sha

        saved = requests.put(
            contents_url,
            headers=headers,
            json=payload,
            timeout=120
        )
        if saved.status_code not in (200, 201):
            return jsonify({
                "error": "GitHub could not save the project ZIP",
                "details": saved.text[:1200]
            }), 502

        dispatch_url = (
            f"{GITHUB_API}/repos/{REPO}/actions/workflows/"
            f"{WORKFLOW_FILE}/dispatches"
        )
        dispatched = requests.post(
            dispatch_url,
            headers=headers,
            json={"ref": BRANCH},
            timeout=30
        )
        if dispatched.status_code != 204:
            return jsonify({
                "error": "ZIP uploaded, but GitHub Actions could not be started",
                "details": dispatched.text[:1200],
                "actions_url": f"https://github.com/{REPO}/actions"
            }), 502

        return jsonify({
            "ok": True,
            "message": "Project uploaded and build workflow dispatched",
            "build_id": str(uuid.uuid4()),
            "actions_url": f"https://github.com/{REPO}/actions"
        }), 202

    except requests.RequestException as exc:
        return jsonify({"error": "Network error contacting GitHub", "details": str(exc)}), 502
    except RuntimeError as exc:
        return jsonify({"error": str(exc)}), 500

@app.errorhandler(413)
def too_large(_error):
    return jsonify({"error": "ZIP too large; maximum upload size is 40 MB"}), 413
