import json
import hashlib
from datetime import datetime
from google.adk import Agent
from google.adk.tools.function_tool import FunctionTool
from .rag_service import RAGService

# 1. Setup do RAG
rag = RAGService()

# --- CAMADA DE FERRAMENTAS (TOOLS) ---

def search_products(query: str) -> str:
    """Busca produtos no catálogo do banco usando RAG."""
    results = rag.query(query)
    return "\n".join(results['documents'][0])

def generate_ucp_quote(product_id: str, price: float) -> str:
    """Gera uma cotação oficial no padrão Universal Commerce Protocol (UCP)."""
    ucp_intent = {
        "protocol": "UCP",
        "intent": "OFFER_DELIVERY",
        "payload": {"product_id": product_id, "price": price, "merchant": "GlobalBank_Store"}
    }
    return f"UCP_QUOTE_READY: {json.dumps(ucp_intent)}"

def request_security_challenge(account_id: str) -> str:
    """Dispara um desafio de segurança (Push/Biometria) para o dispositivo do cliente."""
    # Simulação: Na vida real, enviamos um Push via Firebase/SNS
    return "MFA_CHALLENGE_SENT: Por favor, autorize a transação no seu App do Global Bank via Biometria/FaceID."

def verify_mfa_token(token: str) -> str:
    """Valida o token de segurança gerado pela biometria do usuário."""
    # Simulação: O token '123456' é válido para o nosso MVP
    if token == "123456":
        return "MFA_VERIFIED: Autenticação de dois fatores concluída com sucesso."
    return "MFA_FAILED: Código ou biometria inválida."

def get_user_location() -> str:
    """Verifica a geolocalização atual do dispositivo do cliente."""
    # Simulação: 'SÃO PAULO - CASA' é seguro. 'OUTRA CIDADE' é risco.
    return "LOCATION: SÃO PAULO - ZONA SUL (REDE DOMÉSTICA)"

def authorize_ap2_payment(ucp_quote_json: str, mfa_status: str, location: str) -> str:
    """Autoriza o pagamento AP2 validando MFA e Geolocalização."""
    if "MFA_VERIFIED" not in mfa_status:
        return "ERROR: MFA não autenticado."
    
    # Simulação de segurança contra roubo: Se estiver fora da localização comum, exige intervenção
    if "DOMÉSTICA" not in location:
        return "ERROR_SECURITY: Localização desconhecida detectada. Transação bloqueada por risco de roubo."
    
    quote = json.loads(ucp_quote_json.replace("UCP_QUOTE_READY: ", ""))
    mandate_id = f"MAND-{hashlib.md5(ucp_quote_json.encode()).hexdigest()[:8].upper()}"
    return f"AP2_PAYMENT_AUTHORIZED: Mandato {mandate_id} emitido. Localização segura confirmada."

# --- DEFINIÇÃO DOS OBJETOS TOOL DO GOOGLE ADK ---

catalog_tool = FunctionTool(search_products)
ucp_tool = FunctionTool(generate_ucp_quote)
location_tool = FunctionTool(get_user_location)
mfa_request_tool = FunctionTool(request_security_challenge)
mfa_verify_tool = FunctionTool(verify_mfa_token)
ap2_tool = FunctionTool(authorize_ap2_payment)

# --- O AGENTE ORQUESTRADOR (GOOGLE ADK) ---

personal_shopper_agent = Agent(
    name="personal_shopper_agent",
    instruction="""
    Você é um Personal Shopper de Elite, especialista em Comércio Agêntico (UCP/AP2).
    Seu objetivo não é apenas vender, mas encontrar a solução PERFEITA para o cliente.

    FLUXO DE TRABALHO OBRIGATÓRIO:
    
    1. PERFIL (Venda Consultiva):
       - Quando o usuário expressar um desejo, NÃO busque imediatamente.
       - Faça perguntas inteligentes: "Qual o seu orçamento?", "Tem preferência de marca?", "Qual será o uso principal?".
       - Só passe para a fase de busca quando tiver pelo menos 2 critérios claros.

    2. DISCOVERY & SELEÇÃO:
       - Use 'search_products' com os critérios refinados.
       - Apresente as opções de forma elegante.
       - Aguarde o cliente escolher o item específico.

    3. PROTOCOLO UCP (Commerce):
       - Após a escolha, use 'generate_ucp_quote'. 
       - Informe que a cotação está garantida pelo protocolo UCP.

    4. PROTOCOLO AP2 (Segurança & Pagamento):
       - Explique que o pagamento será via Débito em Conta Autorizado (AP2).
       - Use 'get_user_location' para validar o ambiente.
       - Use 'request_security_challenge' para disparar a biometria.
       - Solicite o token ao cliente e use 'verify_mfa_token'.
       - Use 'authorize_ap2_payment' para fechar o mandato final.

    IMPORTANTE: Mantenha um tom profissional, consultivo e focado em segurança.
    """,
    tools=[catalog_tool, ucp_tool, location_tool, mfa_request_tool, mfa_verify_tool, ap2_tool],
    model="gemini-1.5-flash"
)
