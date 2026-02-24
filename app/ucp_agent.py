import json
from datetime import datetime
from adk import Agent, Tool
from .rag_service import RAGService

# Inicializamos o RAG
rag = RAGService()

# 1. Definimos a Ferramenta (Tool) seguindo o padrão ADK
def search_product_catalog(query: str) -> str:
    """Busca produtos no catálogo do banco usando busca semântica."""
    results = rag.query(query)
    return "\n".join(results['documents'][0])

# Criamos o objeto Tool
catalog_tool = Tool(
    name="search_catalog",
    description="Busca produtos e serviços no catálogo do banco.",
    func=search_product_catalog
)

# 2. Definimos o Agente UCP usando a classe Agent do ADK
ucp_agent = Agent(
    name="UCP Scout Agent",
    instructions="""
    Você é um assistente de descoberta de produtos (UCP).
    Use a ferramenta 'search_catalog' para encontrar o que o usuário deseja.
    Após encontrar, gere um JSON no padrão UCP contendo:
    protocol: UCP, intent: OFFER_DELIVERY, e o payload com product_id, price e description.
    """,
    tools=[catalog_tool],
    model="gemini-1.5-flash"
)

def get_ucp_intent(user_query: str):
    # O ADK cuida da orquestração entre o prompt e a ferramenta
    response = ucp_agent.run(user_query)
    # Aqui extrairíamos o JSON da resposta (simulado para o MVP)
    return {
        "agent_response": response.text,
        "protocol": "UCP",
        "timestamp": datetime.now().isoformat()
    }
