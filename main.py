import flet as ft
from database import Database
from abas.treino import configurar_aba_treino
from abas.historico import configurar_aba_historico
from abas.graficos import configurar_aba_graficos
# --- NOVO IMPORT ---
from abas.agenda import configurar_aba_agenda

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
            
            snack = ft.SnackBar(ft.Text("Série Salva!"), bgcolor="green")
            page.overlay.append(snack)
            snack.open = True
            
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

    # --- MONTAGEM DA TELA ---
    tabs = ft.Tabs(
        selected_index=0,
        animation_duration=300,
        tabs=[
            ft.Tab(text="Treinar", icon=ft.icons.FITNESS_CENTER, content=layout_treino),
            ft.Tab(text="Agenda", icon=ft.icons.CALENDAR_MONTH, content=layout_agenda), # Mudei para ser a 2ª aba
            ft.Tab(text="Histórico", icon=ft.icons.HISTORY, content=layout_historico),
            ft.Tab(text="Gráficos", icon=ft.icons.INSERT_CHART, content=layout_graficos),
        ],
        expand=True,
    )

    page.add(tabs)

    # Inicializa todos os dados
    carregar_treino_func()
    atualizar_historico_func()
    atualizar_dropdown_func()
    carregar_agenda_func() # Inicia a agenda

ft.app(target=main)