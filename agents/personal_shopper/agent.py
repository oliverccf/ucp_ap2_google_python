import json
import hashlib
from google.adk import Agent
from google.adk.tools.function_tool import FunctionTool

# Mock RAG Service for the Web Portal
class RAGService:
    def __init__(self):
        self.products = [
            {"id": "p1", "doc": "Smartphone Apple iPhone 15 Pro, 256GB, Titânio Azul. Preço: R$ 8.200,00.", "price": 8200.0},
            {"id": "p2", "doc": "Smartphone Samsung Galaxy S24 Ultra, 512GB, Câmera 200MP. Preço: R$ 7.900,00.", "price": 7900.0},
            {"id": "p3", "doc": "Relógio de Luxo Rolex Submariner, Aço Oystersteel, Mergulho. Preço: R$ 65.000,00.", "price": 65000.0},
            {"id": "p4", "doc": "Cartão de Crédito Global Black, Sem Anuidade, Benefício: Sala VIP.", "price": 0.0},
            {"id": "p5", "doc": "Seguro Viagem Platinium com cobertura internacional de US$ 100k. Custo: R$ 450,00.", "price": 450.0},
            {"id": "p6", "doc": "Empréstimo Consignado para servidores públicos. Taxa: 1.2%. Limite: R$ 150.000,00.", "price": 150000.0}
        ]
    def query(self, text, n_results=1):
        text = text.lower()
        matches = [p for p in self.products if any(word in p['doc'].lower() for word in text.split())]
        if not matches:
            return {'documents': [["Nenhum produto encontrado"]]}
        return {'documents': [[m['doc'] for m in matches[:n_results]]]}

rag = RAGService()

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

def get_user_location() -> str:
    """Verifica a geolocalização atual do dispositivo do cliente."""
    return "LOCATION: SÃO PAULO - ZONA SUL (REDE DOMÉSTICA)"

def request_security_challenge() -> str:
    """Dispara um desafio de segurança (Push/Biometria) para o dispositivo do cliente."""
    return "MFA_CHALLENGE_SENT: Por favor, autorize a transação no seu App do Global Bank via Biometria/FaceID."

def verify_mfa_token(token: str) -> str:
    """Valida o token de segurança gerado pela biometria do usuário."""
    if token == "123456":
        return "MFA_VERIFIED: Autenticação de dois fatores concluída com sucesso."
    return "MFA_FAILED: Código ou biometria inválida."

def authorize_ap2_payment(ucp_quote_json: str, mfa_status: str, location: str) -> str:
    """Autoriza o pagamento AP2 validando MFA e Geolocalização."""
    if "MFA_VERIFIED" not in mfa_status:
        return "ERROR: MFA não autenticado."
    if "DOMÉSTICA" not in location:
        return "ERROR_SECURITY: Localização desconhecida detectada. Transação bloqueada por risco de roubo."
    
    quote = json.loads(ucp_quote_json.replace("UCP_QUOTE_READY: ", ""))
    mandate_id = f"MAND-{hashlib.md5(ucp_quote_json.encode()).hexdigest()[:8].upper()}"
    return f"AP2_PAYMENT_AUTHORIZED: Mandato {mandate_id} emitido. Localização segura confirmada."

root_agent = Agent(
    name="personal_shopper",
    instruction="""
    Você é um Personal Shopper de Elite, especialista em Comércio Agêntico (UCP/AP2).
    Seu objetivo não é apenas vender, mas encontrar a solução PERFEITA para o cliente.

    FLUXO DE TRABALHO OBRIGATÓRIO:
    1. PERFIL: Faça perguntas de orçamento e preferência.
    2. DISCOVERY: Use 'search_products'.
    3. UCP: Gere a cotação.
    4. SEGURANÇA: Verifique localização, peça MFA e autorize via AP2.
    """,
    tools=[
        FunctionTool(search_products),
        FunctionTool(generate_ucp_quote),
        FunctionTool(get_user_location),
        FunctionTool(request_security_challenge),
        FunctionTool(verify_mfa_token),
        FunctionTool(authorize_ap2_payment)
    ],
    model="gemini-2.5-flash"
)
