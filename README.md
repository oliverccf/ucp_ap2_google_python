# Global Bank Agentic Commerce - UCP & AP2 Implementation (Python)

Este projeto demonstra a implementação de uma experiência de **Comércio Agêntico** utilizando a stack Google Cloud, Python e os protocolos emergentes **UCP** e **AP2**.

O agente atua como um **Personal Shopper de Elite**, guiando o usuário desde a descoberta do produto até a autorização segura do pagamento.

## 🛠 Tecnologias Utilizadas

- **Linguagem:** Python 3.12+
- **Orquestração de Agentes:** Google ADK (Agent Development Kit)
- **Modelo de IA:** Gemini 2.5 Flash (via Vertex AI)
- **Banco de Dados Vetorial:** ChromaDB (para RAG)
- **Portal de Testes:** FastAPI + HTML5/JS

## 🚀 Como Rodar o Projeto

### 1. Pré-requisitos

- Docker e Docker Compose instalados.
- Google Cloud SDK configurado e autenticado.
- Uma conta no Google Cloud com a API Vertex AI habilitada.

### 2. Configuração do Ambiente

Clone o repositório e crie um arquivo `.env` baseado no exemplo:

```bash
cp .env.example .env
```

Edite o `.env` com suas informações:
- `GOOGLE_CLOUD_PROJECT`: Seu Project ID no Google Cloud.
- `GOOGLE_CLOUD_LOCATION`: Localização (ex: `us-central1`).
- `GOOGLE_APPLICATION_CREDENTIALS`: Caminho para o seu arquivo de service account JSON.

### 3. Subindo a Infraestrutura (Banco Vetorial)

O projeto utiliza ChromaDB para o sistema de RAG (Retrieval-Augmented Generation).

```bash
docker-compose up -d
```

Isso iniciará:
- **ChromaDB:** Acessível em `http://localhost:8001`
- **Chroma Viewer:** Painel de visualização em `http://localhost:8082`

### 4. Instalando Dependências Python

Recomendamos o uso de um ambiente virtual:

```bash
python -m venv venv
source venv/bin/activate  # No Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 5. Executando o Agente (Web UI)

Inicie o servidor ADK para a interface web:

```bash
adk web agents
```

O portal estará disponível em `http://localhost:8000`.

## 🧠 Fluxo do Agente

O agente segue um fluxo de trabalho rigoroso definido nos protocolos de comércio agêntico:

1.  **Profilagem:** Entende as necessidades e orçamento do cliente.
2.  **Descoberta (RAG):** Busca produtos no catálogo usando busca semântica no ChromaDB.
3.  **Cotação (UCP):** Gera uma oferta formal no padrão Universal Commerce Protocol.
4.  **Segurança (AP2):** 
    - Verifica geolocalização.
    - Solicita desafio MFA (Biometria/FaceID).
    - Emite o mandato de pagamento AP2.

## 📚 Links Úteis

- **UCP (Universal Commerce Protocol):** [Saiba mais aqui](https://developers.google.com/merchant/ucp)
- **AP2 (Authentication & Payment 2.0):** [Saiba mais aqui](https://cloud.google.com/blog/products/ai-machine-learning/announcing-agents-to-payments-ap2-protocol)
