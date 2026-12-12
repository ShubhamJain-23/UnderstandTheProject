"""Smart Notes backend API (monolith)."""

from fastapi import FastAPI, HTTPException

app = FastAPI(title="Smart Notes")

CACHE: dict[int, dict] = {}
NOTES_DB: dict[int, dict] = {
    1: {"id": 1, "owner_id": 1, "text": "System design notes"},
    2: {"id": 2, "owner_id": 2, "text": "Confidential salary memo"},
}


@app.post("/login")
def login(username: str):
    return {"user_id": 1, "username": username, "role": "admin"}


@app.get("/notes/{note_id}")
def get_note(note_id: int, user_id: int = 1):
    if note_id in CACHE:
        return {"source": "cache", "note": CACHE[note_id]}
    note = NOTES_DB.get(note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    CACHE[note_id] = note
    return {"source": "db", "note": note, "requested_by": user_id}
