"""
Apex Sports Club - Backend REST API Server
Flask + MongoDB 3-Tier Microservice
"""
import os
import socket
from datetime import datetime, timezone
from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
from bson.objectid import ObjectId

app = Flask(__name__)
CORS(app)

# Database Configuration
MONGO_URI = os.getenv("MONGO_URI", "mongodb://database:27017/devops_db")
PORT = int(os.getenv("PORT", 5000))

mongo_client = None
db = None


def get_db():
    """Lazy MongoDB connection with automatic retry on reconnect."""
    global mongo_client, db
    if db is None:
        try:
            client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2500)
            client.admin.command("ping")
            mongo_client = client
            db = client.get_default_database()
        except Exception as e:
            app.logger.warning(f"MongoDB connection notice: {e}")
            return None
    return db


def serialize_player(doc):
    return {
        "id": str(doc["_id"]),
        "name": doc.get("name", ""),
        "email": doc.get("email", ""),
        "sport": doc.get("sport", ""),
        "skill_level": doc.get("skill_level", "Intermediate"),
        "slot": doc.get("slot", "Evening"),
        "notes": doc.get("notes", ""),
        "registered_at": doc.get("registered_at", ""),
    }


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint verifying backend and database status."""
    database = get_db()
    db_status = "connected"
    if database is None:
        db_status = "disconnected"
    else:
        try:
            mongo_client.admin.command("ping")
        except Exception:
            db_status = "unreachable"

    return jsonify({
        "status": "healthy",
        "service": "apex-sports-club-backend",
        "hostname": socket.gethostname(),
        "database": db_status,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }), 200


@app.route("/api/players", methods=["GET"])
def get_players():
    """Retrieve all sports player registrations from MongoDB."""
    database = get_db()
    if database is None:
        return jsonify({"status": "standby", "players": []}), 200

    try:
        cursor = database["players"].find().sort("_id", -1).limit(100)
        players = [serialize_player(doc) for doc in cursor]
        return jsonify({"status": "success", "players": players}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e), "players": []}), 500


@app.route("/api/players", methods=["POST"])
def add_player():
    """Register a new player in MongoDB."""
    database = get_db()
    if database is None:
        return jsonify({"status": "error", "message": "Database not available"}), 503

    data = request.get_json(force=True, silent=True) or {}
    name = data.get("name", "").strip()
    email = data.get("email", "").strip()
    sport = data.get("sport", "Cricket").strip()
    skill_level = data.get("skill_level", "Intermediate").strip()
    slot = data.get("slot", "Evening").strip()
    notes = data.get("notes", "").strip()

    if not name or not email:
        return jsonify({"status": "error", "message": "Name and email are required"}), 400

    player_doc = {
        "name": name,
        "email": email,
        "sport": sport,
        "skill_level": skill_level,
        "slot": slot,
        "notes": notes,
        "registered_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    try:
        result = database["players"].insert_one(player_doc)
        player_doc["_id"] = result.inserted_id
        return jsonify({
            "status": "success",
            "inserted_id": str(result.inserted_id),
            "player": serialize_player(player_doc),
        }), 201
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route("/api/players/<player_id>", methods=["DELETE"])
def delete_player(player_id):
    """Delete a player registration by ID."""
    database = get_db()
    if database is None:
        return jsonify({"status": "error", "message": "Database not available"}), 503

    try:
        res = database["players"].delete_one({"_id": ObjectId(player_id)})
        if res.deleted_count > 0:
            return jsonify({"status": "success", "message": "Player deleted"}), 200
        return jsonify({"status": "error", "message": "Player not found"}), 404
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route("/api/records", methods=["GET"])
def get_records():
    """Backwards-compatible alias for /api/players."""
    return get_players()


if __name__ == "__main__":
    print(f"Starting Apex Sports Club Backend API on http://0.0.0.0:{PORT}")
    print(f"MongoDB Target: {MONGO_URI}")
    app.run(host="0.0.0.0", port=PORT, debug=False)
