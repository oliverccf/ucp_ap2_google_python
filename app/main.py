import os
import uuid
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from google.adk import Runner
from google.adk.sessions.in_memory_session_service import InMemorySessionService
from google.genai import types

from .unified_agent import personal_shopper_agent

app = FastAPI(title="Global Bank - Agentic Commerce")

# Setup do ADK
session_service = InMemorySessionService()
runner = Runner(
    app_name="GlobalBankAgent",
    agent=personal_shopper_agent,
    session_service=session_service
)

from typing import Optional

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

# Servir arquivos estáticos (Frontend)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/")
def read_index():
    return FileResponse("app/static/index.html")

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    user_id = "user_oliver"
    # Trata string vazia como None
    s_id = request.session_id if request.session_id and request.session_id.strip() else None
    session_id = s_id or str(uuid.uuid4())

    print(f"--- Chat Request ---")
    print(f"Session ID: {session_id}")

    # Garante que a sessão existe no serviço
    try:
        await session_service.get_session(app_name="GlobalBankAgent", user_id=user_id, session_id=session_id)
        print(f"Sessão encontrada.")
    except Exception:
        print(f"Sessão não encontrada. Criando nova...")
        await session_service.create_session(
            app_name="GlobalBankAgent",
            user_id=user_id,
            session_id=session_id
        )

    new_message = types.Content(
        role="user",
        parts=[types.Part.from_text(text=request.message)]
    )

    response_text = ""
    try:
        print(f"Iniciando runner para sessão {session_id}...")
        for event in runner.run(
            user_id=user_id,
            session_id=session_id,
            new_message=new_message
        ):
            if hasattr(event, 'content') and event.content:
                for part in event.content.parts:
                    if part.text:
                        response_text += part.text
            elif hasattr(event, 'text') and event.text:
                response_text += event.text
            
            # Algumas versões do ADK colocam a resposta em part.text diretamente no event
            if not response_text and hasattr(event, 'parts'):
                 for part in event.parts:
                     if hasattr(part, 'text') and part.text:
                         response_text += part.text
        
        print(f"Resposta gerada: {response_text[:50]}...")
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Erro no Agente: {str(e)}")

    return {
        "response": response_text or "Desculpe, não consegui processar sua mensagem.",
        "session_id": session_id
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
