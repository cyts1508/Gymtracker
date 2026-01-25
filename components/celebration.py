import flet as ft
import random

# --- LISTA DE GIFS (Podes adicionar ou remover links aqui) ---
# --- LISTA DE GIFS LOCAIS ---
# Certifica-te que os arquivos existem na pasta assets/gifs/
GIFS_CELEBRACAO = [
    "gifs/1.gif",
    "gifs/2.gif",
    "gifs/3.gif",
    "gifs/4.gif"
    # Adiciona quantos tiveres baixado
]

class CelebrationManager:
    def __init__(self, page: ft.Page):
        self.page = page
        
        # Componente de imagem que será atualizado dinamicamente
        self.img_gif = ft.Image(
            src="", 
            width=400, 
            height=300, 
            fit=ft.ImageFit.CONTAIN,
            border_radius=10,
            visible=False 
        )
        
        # Dialog pré-configurado
        self.dlg_celebracao = ft.AlertDialog(
            content=ft.Container(
                content=ft.Column([
                    ft.Text("BOA! EXCELENTE TRABALHO! 🔥", size=20, weight="bold", text_align="center"),
                    self.img_gif
                ], tight=True, horizontal_alignment="center"),
                padding=10
            ),
            actions=[ft.TextButton("Fechar", on_click=self.fechar)],
            actions_alignment="center"
        )

    def mostrar_celebracao(self):
        """Sorteia um GIF e mostra o dialog de celebração"""
        if GIFS_CELEBRACAO:
            gif_escolhido = random.choice(GIFS_CELEBRACAO)
            self.img_gif.src = gif_escolhido
            self.img_gif.visible = True
        else:
            self.img_gif.visible = False
            
        self.page.dialog = self.dlg_celebracao
        self.dlg_celebracao.open = True
        self.page.update()

    def fechar(self, e=None):
        self.dlg_celebracao.open = False
        self.page.update()
