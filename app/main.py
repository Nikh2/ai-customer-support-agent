import json, uuid
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from app.schemas import ChatRequest, FeedbackInput
from app.database import init_db, connect
from app.agent import answer
from app.guardrails import redact_pii

app = FastAPI(title="AI Customer Support & Resolution Agent", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173","http://127.0.0.1:5173"],
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.on_event("startup")
def startup():
    init_db()

@app.get("/health")
def health():
    return {"status":"ok"}

@app.post("/chat")
def chat(payload: ChatRequest):
    result = answer(payload.message, payload.conversation_id)
    # Store only redacted message text in logs/database.
    with connect() as con:
        con.execute("INSERT OR IGNORE INTO conversations(conversation_id) VALUES (?)", (result["conversation_id"],))
        con.execute("INSERT INTO messages(conversation_id,role,content) VALUES (?,?,?)",
                    (result["conversation_id"], "user", redact_pii(payload.message)))
        con.execute("INSERT INTO messages(conversation_id,role,content) VALUES (?,?,?)",
                    (result["conversation_id"], "assistant", redact_pii(result["answer"])))
    return result

@app.post("/chat/stream")
def chat_stream(payload: ChatRequest):
    result = answer(payload.message, payload.conversation_id)
    def events():
        # SSE-compatible chunked output. For true token-by-token streaming, use provider streaming.
        words = result["answer"].split()
        for word in words:
            yield f"data: {json.dumps({'token': word + ' '})}\n\n"
        yield f"data: {json.dumps({'done': True, 'conversation_id': result['conversation_id'], 'sources': result['sources'], 'handoff': result['handoff']})}\n\n"
    return StreamingResponse(events(), media_type="text/event-stream")

@app.post("/feedback")
def feedback(payload: FeedbackInput):
    with connect() as con:
        con.execute("INSERT INTO feedback(conversation_id,rating,comment) VALUES (?,?,?)",
                    (payload.conversation_id, payload.rating, redact_pii(payload.comment)))
    return {"saved": True}

@app.get("/orders/{order_id}")
def get_order(order_id: str):
    from app.tools import lookup_order
    from fastapi import HTTPException
    result = lookup_order({"order_id":order_id})
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result
