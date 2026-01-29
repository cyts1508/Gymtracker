# --- ARQUIVO: api.py ---
import requests
import base64


class FitnessAPI:
    def __init__(self):
        self.api_key = "8e8c4c01famsh83dd03278c45e85p1a04dcjsn29d48f5adca8"
        self.host = "exercisedb.p.rapidapi.com"
        self.base_url = "https://exercisedb.p.rapidapi.com"

    def obter_imagem_por_id(self, exercise_id):
        """
        Busca a imagem SOMENTE quando solicitada.
        Retorna string Base64 ou None.
        """
        url = f"{self.base_url}/image"
        querystring = {"resolution": "360", "exerciseId": exercise_id}
        
        headers = {
            "x-rapidapi-key": self.api_key,
            "x-rapidapi-host": self.host
        }

        try:
            response = requests.get(url, headers=headers, params=querystring)
            if response.status_code == 200:
                return base64.b64encode(response.content).decode('utf-8')
            return None
        except:
            return None

    def buscar_exercicios(self, termo):
        """
        Busca apenas os metadados (Nome, ID, Músculo).
        NÃO baixa a imagem automaticamente para economizar API.
        """
        if not self.api_key or self.api_key == "SUA_CHAVE_AQUI":
            return []

        url = f"{self.base_url}/exercises/name/{termo}"
        headers = {
            "x-rapidapi-key": self.api_key,
            "x-rapidapi-host": self.host
        }

        try:
            querystring = {"limit": "10"} # Podemos aumentar o limite agora que é leve!
            response = requests.get(url, headers=headers, params=querystring)
            
            if response.status_code == 200:
                dados = response.json()
                resultados = []
                
                for item in dados:
                    resultados.append({
                        "id": item.get("id"),
                        "nome": item.get("name", "").title(), 
                        "musculo": item.get("target", "").title()
                        # Nota: Removemos o download da imagem daqui
                    })
                return resultados
            return []
        except Exception as e:
            print(f"Erro: {e}")
            return []