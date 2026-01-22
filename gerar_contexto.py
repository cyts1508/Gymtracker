import os
import pyperclip  # Você precisará instalar: pip install pyperclip

# Arquivos ou pastas para ignorar
IGNORAR = {'__pycache__', '.git', 'gerar_contexto.py', 'treino.db'}

def obter_conteudo_projeto():
    texto_final = "Aqui está o contexto atual do projeto GymTracker:\n\n"
    
    # Pega o diretório atual onde o script está
    raiz = os.getcwd()

    for pasta_atual, subpastas, arquivos in os.walk(raiz):
        # Remove pastas ignoradas da busca
        subpastas[:] = [d for d in subpastas if d not in IGNORAR]
        
        for arquivo in arquivos:
            if arquivo in IGNORAR or not arquivo.endswith('.py'):
                continue
                
            caminho_completo = os.path.join(pasta_atual, arquivo)
            caminho_relativo = os.path.relpath(caminho_completo, raiz)
            
            texto_final += f"--- ARQUIVO: {caminho_relativo} ---\n"
            try:
                with open(caminho_completo, 'r', encoding='utf-8') as f:
                    texto_final += f.read() + "\n\n"
            except Exception as e:
                texto_final += f"# Erro ao ler arquivo: {e}\n\n"

    return texto_final

if __name__ == "__main__":
    try:
        conteudo = obter_conteudo_projeto()
        pyperclip.copy(conteudo)
        print("✅ Todo o código do projeto foi copiado para o Clipboard!")
        print("👉 Agora é só dar 'Ctrl+V' no chat com a IA.")
    except ImportError:
        print("❌ Erro: Instale a biblioteca pyperclip com: pip install pyperclip")