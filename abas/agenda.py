# --- ARQUIVO: abas/agenda.py ---
import flet as ft
import calendar
import datetime
import random 
from components.celebration import CelebrationManager # <--- Novo Import

def configurar_aba_agenda(db, page):
    
    # Variáveis de Estado
    hoje = datetime.date.today()
    ano_atual = today_year = hoje.year
    mes_atual = today_month = hoje.month

    # Instancia o gerenciador de celebração
    celebration_manager = CelebrationManager(page)

    # Componentes da Interface
    container_calendario = ft.Column()
    lbl_mes_ano = ft.Text(f"{calendar.month_name[mes_atual]} {ano_atual}", size=20, weight="bold", color="white")
    
    dd_treinos = ft.Dropdown(
        label="Qual treino você fez hoje?",
        options=[],
        width=250
    )

    # --- 1. POP-UP DE DETALHES (Quando clica no dia verde) ---
    lista_detalhes = ft.ListView(expand=True, spacing=10, padding=20)
    dlg_detalhes = ft.AlertDialog(
        title=ft.Text("Detalhes do Treino"),
        content=ft.Container(
            content=lista_detalhes,
            width=400, height=300,
        ),
        actions=[ft.TextButton("Fechar", on_click=lambda e: fechar_dialogo(dlg_detalhes))]
    )

    def fechar_dialogo(dialogo):
        dialogo.open = False
        page.update()

    # --- FUNÇÕES ---

    def abrir_detalhes_click(e):
        """Abre o histórico do dia"""
        dados_dia = e.control.data
        data_clicada = dados_dia['data']
        nome_template = dados_dia['nome']

        # Formata data
        data_obj = datetime.datetime.strptime(data_clicada, "%Y-%m-%d")
        data_fmt = data_obj.strftime("%d/%m/%Y")
        
        dlg_detalhes.title.value = f"Treino: {data_fmt}"
        
        # Busca dados
        historico_dia = db.ler_historico_por_data(data_clicada)
        
        lista_detalhes.controls.clear()
        lista_detalhes.controls.append(
            ft.Container(
                bgcolor=ft.Colors.CYAN_900, padding=10, border_radius=5,
                content=ft.Row([ft.Icon(ft.Icons.ASSIGNMENT, color="white"), ft.Text(f"Ficha: {nome_template}", weight="bold")])
            )
        )
        lista_detalhes.controls.append(ft.Divider())

        if not historico_dia:
            lista_detalhes.controls.append(ft.Text("Apenas check-in realizado.", color="grey", italic=True))
        else:
            for item in historico_dia:
                exercicio, peso, reps = item
                lista_detalhes.controls.append(
                    ft.ListTile(
                        leading=ft.Icon(ft.Icons.FITNESS_CENTER, size=20),
                        title=ft.Text(exercicio, weight="bold"),
                        subtitle=ft.Text(f"{peso} kg  |  {reps} reps"),
                        dense=True
                    )
                )

        page.dialog = dlg_detalhes
        dlg_detalhes.open = True
        page.update()

    def atualizar_opcoes_treino():
        templates = db.listar_templates()
        dd_treinos.options = [ft.dropdown.Option(t[1]) for t in templates]
        try:
            dd_treinos.update()
        except:
            pass  # Controle ainda não foi adicionado à página

    def registrar_checkin(e):
        """Salva o check-in e MOSTRA O GIF"""
        if not dd_treinos.value:
            page.overlay.append(ft.SnackBar(ft.Text("Selecione um treino!"), bgcolor="red", open=True))
            page.update()
            return

        sucesso = db.fazer_checkin(dd_treinos.value)
        
        if sucesso:
            # --- LÓGICA DO GIF ESTÁ AGORA MODULARIZADA ---
            celebration_manager.mostrar_celebracao()
            
            # 4. Atualiza o calendário
            renderizar_calendario()
        else:
            page.overlay.append(ft.SnackBar(ft.Text("Você já treinou hoje!"), bgcolor="orange", open=True))
        
        page.update()

    def renderizar_calendario():
        container_calendario.controls.clear()
        
        # Cabeçalho Dias
        dias_semana = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
        row_semana = ft.Row(alignment="spaceBetween")
        for d in dias_semana:
            row_semana.controls.append(
                ft.Container(content=ft.Text(d, color="grey", size=12), width=40, alignment=ft.Alignment.CENTER)
            )
        container_calendario.controls.append(row_semana)
        container_calendario.controls.append(ft.Divider(height=10, color="transparent"))

        cal = calendar.monthcalendar(ano_atual, mes_atual)
        dados_checkins = db.ler_checkins_do_mes(mes_atual, ano_atual)
        
        dias_treinados = {}
        for item in dados_checkins:
            data_str, nome_treino = item
            dia_int = int(data_str.split("-")[2]) 
            dias_treinados[dia_int] = nome_treino

        for semana in cal:
            row = ft.Row(alignment="spaceBetween")
            for dia in semana:
                if dia == 0:
                    card_dia = ft.Container(width=40, height=40)
                else:
                    treinou = dia in dias_treinados
                    cor_bg = ft.Colors.GREEN_700 if treinou else ft.Colors.SURFACE_BRIGHT
                    texto_dia = str(dia)
                    data_completa = f"{ano_atual}-{mes_atual:02d}-{dia:02d}"
                    dados_evento = {'data': data_completa, 'nome': dias_treinados.get(dia, "")}

                    conteudo = ft.Column([
                        ft.Text(texto_dia, weight="bold" if treinou else "normal"),
                        ft.Icon(ft.Icons.CHECK, size=15, color="white") if treinou else ft.Container()
                    ], alignment="center", spacing=0, horizontal_alignment="center")

                    card_dia = ft.Container(
                        content=conteudo,
                        width=40, height=45,
                        bgcolor=cor_bg, border_radius=8, alignment=ft.Alignment.CENTER,
                        border=ft.Border.all(1, "green") if treinou else None,
                        on_click=abrir_detalhes_click if treinou else None,
                        data=dados_evento if treinou else None,
                        ink=True if treinou else False
                    )
                
                row.controls.append(card_dia)
            container_calendario.controls.append(row)
            container_calendario.controls.append(ft.Divider(height=5, color="transparent"))

        try:
            container_calendario.update()
        except:
            pass  # Controle ainda não foi adicionado à página

    # Layout Principal
    layout = ft.Container(
        padding=20,
        expand=True,
        content=ft.Column([
            ft.Text("Check-in de Treinos", size=24, weight="bold"),
            
            ft.Container(
                padding=15,
                bgcolor=ft.Colors.SURFACE_BRIGHT,
                border_radius=10,
                content=ft.Column([
                    ft.Text("Marcar treino de hoje:", size=16),
                    dd_treinos,
                    ft.Button("Confirmar Treino Concluído", icon=ft.Icons.CHECK_CIRCLE, bgcolor="green", color="white", on_click=registrar_checkin, width=300)
                ], horizontal_alignment="center")
            ),
            
            ft.Divider(),
            
            ft.Container(
                padding=10,
                border=ft.Border.all(1, ft.Colors.GREY_800),
                border_radius=10,
                content=ft.Column([
                    ft.Row([lbl_mes_ano], alignment="center"),
                    ft.Divider(),
                    container_calendario
                ])
            )
        ], scroll="auto")
    )

    def carregar_agenda_wrapper():
        atualizar_opcoes_treino()
        renderizar_calendario()

    return layout, carregar_agenda_wrapper