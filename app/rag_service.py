import os
import requests
import json

class RAGService:
    def __init__(self, host="localhost", port=8001):
        # Usando a URL base correta para v2
        self.host = host
        self.port = port
        self.base_url = f"http://{host}:{port}/api/v2"
        self.tenant = "default_tenant"
        self.database = "default_database"
        self.collection_name = "bank_products"
        self._ensure_collection()

    def _get_api_path(self, endpoint):
        return f"{self.base_url}/tenants/{self.tenant}/databases/{self.database}/{endpoint}"

    def _ensure_collection(self):
        """Garante que a coleção existe e está populada no Docker."""
        try:
            # Em v2, a criação e verificação mudaram levemente se usar requests
            # Tenta criar a coleção
            requests.post(
                self._get_api_path("collections"), 
                json={"name": self.collection_name, "metadata": None, "get_or_create": True}
            )
            
            # Pega o ID da coleção para consultas
            col_res = requests.get(self._get_api_path(f"collections/{self.collection_name}"))
            if col_res.status_code == 200:
                self.collection_id = col_res.json()['id']
                
                # Verifica se precisa popular
                count_res = requests.get(f"{self.base_url}/collections/{self.collection_id}/count")
                if count_res.status_code == 200 and count_res.json() == 0:
                    print("Populando ChromaDB no Docker via API v2...")
                    self._seed_data()
            else:
                print(f"Erro ao obter coleção: {col_res.text}")
        except Exception as e:
            print(f"Aviso: Não foi possível conectar ao ChromaDB no Docker ({e}). Usando mock local.")

    def _seed_data(self):
        # Payload de dados reais
        payload = {
            "documents": [
                "Smartphone Apple iPhone 15 Pro, 256GB, Titânio Azul. Preço: R$ 8.200,00.",
                "Smartphone Samsung Galaxy S24 Ultra, 512GB, Câmera 200MP. Preço: R$ 7.900,00.",
                "Relógio de Luxo Rolex Submariner, Aço Oystersteel. Preço: R$ 65.000,00.",
                "Empréstimo Consignado de até R$ 150.000,00 com taxa de 1.2%."
            ],
            "metadatas": [{"id": "p1"}, {"id": "p2"}, {"id": "p3"}, {"id": "p4"}],
            "ids": ["p1", "p2", "p3", "p4"]
        }
        requests.post(f"{self.base_url}/collections/{self.collection_id}/add", json=payload)

    def query(self, text, n_results=1):
        """Realiza busca vetorial real no ChromaDB via REST API v2."""
        try:
            payload = {"query_texts": [text], "n_results": n_results}
            res = requests.post(f"{self.base_url}/collections/{self.collection_id}/query", json=payload)
            return res.json()
        except Exception as e:
            print(f"Erro na query: {e}")
            # Fallback seguro para o chat não travar
            return {'documents': [[f"Resultado para '{text}' (Offline)"]]}
