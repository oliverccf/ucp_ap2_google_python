import hashlib
from datetime import datetime
from adk import Agent

# 1. Definimos o Agente AP2 usando ADK
# Ele não precisa de ferramentas externas neste MVP, apenas raciocínio de risco.
ap2_agent = Agent(
    name="AP2 Vault Agent",
    instructions="""
    Você é um agente de segurança financeira (AP2).
    Sua tarefa é analisar solicitações de compra e decidir se autoriza ou não.
    Regra: Se o valor for suspeito ou o produto não condizer com o perfil, REJEITE.
    Sempre retorne o status 'AUTHORIZED' ou 'REJECTED'.
    """,
    model="gemini-1.5-flash"
)

def authorize_payment(ucp_data: str):
    # O AP2 Agent analisa os dados vindos do UCP Agent
    analysis = ap2_agent.run(f"Analise esta oferta UCP para autorização AP2: {ucp_data}")
    
    # Lógica de geração do mandato (simulada)
    status = "AUTHORIZED" if "AUTHORIZED" in analysis.text.upper() else "REJECTED"
    
    mandate = {
        "protocol": "AP2",
        "status": status,
        "mandate_id": f"MAND-{hashlib.md5(analysis.text.encode()).hexdigest()[:8].upper()}",
        "analysis_summary": analysis.text[:100]
    }
    return mandate
