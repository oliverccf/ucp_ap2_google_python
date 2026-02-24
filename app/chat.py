import os
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

import asyncio
import os
import uuid
from google.adk import Runner, Agent
from google.adk.sessions.in_memory_session_service import InMemorySessionService
from google.genai import types
from .unified_agent import personal_shopper_agent

async def main_async():
    print("=== BEM-VINDO AO GLOBAL BANK (Powered by Google ADK) ===")
    print("Protocolos Ativos: UCP (Commerce) & AP2 (Payments)")
    print("(Digite 'sair' para encerrar)\n")

    # Inicializa o Runner com o Agente e um serviço de sessão em memória
    session_service = InMemorySessionService()
    runner = Runner(
        app_name="GlobalBankAgent",
        agent=personal_shopper_agent,
        session_service=session_service
    )
    
    user_id = "user_oliver"
    session_id = str(uuid.uuid4())

    # Garantir que a sessão existe antes de rodar
    session_service.create_session(
        app_name="GlobalBankAgent",
        user_id=user_id,
        session_id=session_id
    )

    while True:
        user_input = input("Você: ")
        if user_input.lower() in ['sair', 'exit', 'quit']:
            break
        
        # Cria o conteúdo da mensagem
        new_message = types.Content(
            role="user",
            parts=[types.Part.from_text(text=user_input)]
        )
        
        # Executa o runner e consome os eventos
        # Runner.run é um gerador síncrono que embrulha o assíncrono
        print("\nAgente: ", end="", flush=True)
        for event in runner.run(
            user_id=user_id,
            session_id=session_id,
            new_message=new_message
        ):
            # No ADK, o evento final geralmente contém o texto ou partes dele
            if hasattr(event, 'content') and event.content:
                for part in event.content.parts:
                    if part.text:
                        print(part.text, end="", flush=True)
            elif hasattr(event, 'text') and event.text:
                 print(event.text, end="", flush=True)
        
        print("\n")

if __name__ == "__main__":
    try:
        asyncio.run(main_async())
    except KeyboardInterrupt:
        pass
