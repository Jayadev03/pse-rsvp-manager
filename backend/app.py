"""
Event RSVP Manager - Backend API
=================================
A lightweight Flask service that stores guest RSVP responses in a JSON file.

Endpoints:
    POST /rsvp     -> save a single RSVP (name, attending, message)
    GET  /guests   -> return the full list of RSVPs
    GET  /stats    -> return counts grouped by attendance status
    GET  /health   -> simple liveness check for deployment platforms

Design rationale:
    The target users are hosts of small, informal events. A full relational
    database (PostgreSQL, MySQL) would be over-engineering for the expected
    data volume (tens, not millions, of rows). A flat JSON file keeps the
    system dependency-free, easy to back up (one file), and trivial to deploy.
    This is documented as deliberate scope, not an oversight - see the
    technical-debt section of the architecture documentation.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime, timezone
import json
import os

app = Flask(__name__)
CORS(app)  # Allow the browser front end to call this API from another origin.

# Store the data file next to this script so the working directory does not matter.
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rsvps.json")

# Accepted attendance values. Anything else is rejected by the validator.
VALID_ATTENDING = {"Yes", "No", "Maybe"}


def load_rsvps():
    """Read every stored RSVP. Returns an empty list if the file is absent or corrupt."""
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            # A corrupt or unreadable file should not crash the API; start fresh.
            return []
    return []


def save_rsvps(data):
    """Persist the full RSVP list back to disk as pretty-printed JSON."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


@app.route("/rsvp", methods=["POST"])
def save_rsvp():
    """Validate and store one RSVP submission."""
    data = request.get_json(silent=True)

    # Reject empty bodies or bodies missing the required fields.
    if not data or "name" not in data or "attending" not in data:
        return jsonify({"error": "Missing required fields: name and attending."}), 400

    name = str(data.get("name", "")).strip()
    attending = str(data.get("attending", "")).strip()
    message = str(data.get("message", "")).strip()

    # Field-level validation gives the user a clear reason on failure.
    if not name:
        return jsonify({"error": "Name cannot be empty."}), 400
    if len(name) > 80:
        return jsonify({"error": "Name is too long (max 80 characters)."}), 400
    if attending not in VALID_ATTENDING:
        return jsonify({"error": "Attending must be Yes, No, or Maybe."}), 400
    if len(message) > 500:
        return jsonify({"error": "Message is too long (max 500 characters)."}), 400

    entry = {
        "name": name,
        "attending": attending,
        "message": message,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

    rsvps = load_rsvps()
    rsvps.append(entry)
    save_rsvps(rsvps)
    return jsonify({"message": "RSVP saved", "entry": entry}), 201


@app.route("/guests", methods=["GET"])
def get_guests():
    """Return the complete list of RSVPs."""
    return jsonify(load_rsvps())


@app.route("/stats", methods=["GET"])
def get_stats():
    """Return a count of responses grouped by attendance status."""
    rsvps = load_rsvps()
    stats = {"Yes": 0, "No": 0, "Maybe": 0, "total": len(rsvps)}
    for r in rsvps:
        status = r.get("attending")
        if status in stats:
            stats[status] += 1
    return jsonify(stats)


@app.route("/health", methods=["GET"])
def health():
    """Liveness probe used by hosting platforms (Render, Railway, etc.)."""
    return jsonify({"status": "ok"}), 200


if __name__ == "__main__":
    # In production the host/port are supplied by the platform via env vars.
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
