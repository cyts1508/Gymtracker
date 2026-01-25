import flet as ft
from database import Database
from abas.treino import configurar_aba_treino
from abas.historico import configurar_aba_historico
from abas.graficos import configurar_aba_graficos
# --- NOVO IMPORT ---
from abas.agenda import configurar_aba_agenda
from components.celebration import CelebrationManager # <--- Novo Import

def main(page: ft.Page):
    # --- CONFIGURAÇÃO VISUAL (UI/UX) ---
    page.title = "GymTracker Pro"
    page.theme_mode = ft.ThemeMode.DARK # Modo escuro chique
    page.padding = 0 # Remove bordas brancas laterais
    
    # Configuração de Janela (estilo Mobile)
    page.window.width = 390
    page.window.height = 800
    page.window.resizable = False # Impede que estiquem e quebrem o layout
    
    # Paleta de Cores Personalizada
    page.theme = ft.Theme(
        color_scheme_seed=ft.colors.INDIGO, # Cor principal
        visual_density=ft.VisualDensity.COMFORTABLE,
    )

    db = Database()
    
    # Instancia o gerenciador de celebração (GLOBAL)
    celebration_manager = CelebrationManager(page)

    # --- POP-UP DE REGISTRO (GLOBAL) ---
    txt_peso = ft.TextField(label="Peso (kg)", width=100, text_align="center", keyboard_type=ft.KeyboardType.NUMBER)
    txt_reps = ft.TextField(label="Reps", width=100, text_align="center", keyboard_type=ft.KeyboardType.NUMBER)
    exercicio_atual_label = ft.Text("", weight="bold", size=18)
    
    dlg_treino = ft.AlertDialog(
        title=ft.Text("Registrar Série", text_align="center"),
        content=ft.Column([
            ft.Container(content=exercicio_atual_label, alignment=ft.alignment.center),
            ft.Row([txt_peso, txt_reps], alignment="center")
        ], height=110, tight=True),
        actions=[], 
        actions_alignment="center",
    )
    page.overlay.append(dlg_treino)

    def fechar_registro(e):
        dlg_treino.open = False
        page.update()

    def salvar_serie(e):
        if txt_peso.value and txt_reps.value:
            db.salvar_progresso(exercicio_atual_label.value, txt_peso.value, txt_reps.value)
            
            # snack = ft.SnackBar(ft.Text("Série Salva!"), bgcolor="green")
            # page.overlay.append(snack)
            # snack.open = True
            
            # --- MOSTRA CELEBRAÇÃO ---
            celebration_manager.mostrar_celebracao()
            
            dlg_treino.open = False
            txt_peso.value = ""
            txt_reps.value = ""
            
            atualizar_historico_func() 
            page.update()

    dlg_treino.actions = [
        ft.TextButton("Cancelar", on_click=fechar_registro),
        ft.ElevatedButton("Salvar", on_click=salvar_serie, bgcolor="blue", color="white")
    ]

    def abrir_popup_registro(e):
        exercicio_atual_label.value = e.control.data
        dlg_treino.open = True
        page.update()

    # --- CONFIGURAÇÃO DAS ABAS ---
    layout_graficos, atualizar_dropdown_func = configurar_aba_graficos(db)
    
    layout_treino, carregar_treino_func = configurar_aba_treino(
        db, page, abrir_popup_registro, atualizar_dropdown_func
    )
    
    layout_historico, atualizar_historico_func = configurar_aba_historico(db, page)
    
    # --- NOVA ABA AGENDA ---
    layout_agenda, carregar_agenda_func = configurar_aba_agenda(db, page)

    # --- FUNÇÃO DE CONTROLE DE ABAS (ROBUSTA E SEM ERROS) ---
    # Configuração das abas: Lista de tuplas (Tab, Função de Atualização)
    # Assim a ordem pode mudar à vontade e o 'data' não quebra o construtor
    configuracao_abas = [
        (
            ft.Tab(text="Treinar", icon=ft.icons.FITNESS_CENTER, content=layout_treino),
            carregar_treino_func
        ),
        (
            ft.Tab(text="Agenda", icon=ft.icons.CALENDAR_MONTH, content=layout_agenda),
            carregar_agenda_func
        ),
        (
            ft.Tab(text="Histórico", icon=ft.icons.HISTORY, content=layout_historico),
            atualizar_historico_func
        ),
        (
            ft.Tab(text="Gráficos", icon=ft.icons.INSERT_CHART, content=layout_graficos),
            atualizar_dropdown_func
        ),
    ]

    def mudanca_aba(e):
        index = e.control.selected_index
        # Pega a tupla correspondente ao índice
        if 0 <= index < len(configuracao_abas):
            _, funcao_atualizacao = configuracao_abas[index]
            if funcao_atualizacao:
                funcao_atualizacao()
        page.update()

    # --- MONTAGEM DA TELA ---
    tabs = ft.Tabs(
        selected_index=0,
        animation_duration=300,
        on_change=mudanca_aba,
        tabs=[item[0] for item in configuracao_abas], # Extrai apenas os objetos Tab
        expand=True,
    )

    page.add(tabs)

    # Inicializa todos os dados
    carregar_treino_func()
    atualizar_historico_func()
    atualizar_dropdown_func()
    carregar_agenda_func() # Inicia a agenda

# No final do arquivo main.py
if __name__ == "__main__":
    # Adicionamos assets_dir="assets" aqui:
    ft.app(target=main, assets_dir="assets")
