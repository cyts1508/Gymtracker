import flet as ft
import flet_charts as fch
import datetime

def configurar_aba_graficos(db):
    dd_grafico_exercicio = ft.Dropdown(label="Selecione o Exercício", options=[], width=300)
    
    # Tabs para seleção de métrica (NOVA API FLET 0.80+)
    tabs_tipo_grafico = ft.Tabs(
        selected_index=0,
        length=3,
        height=50,
        content=ft.Column(
            controls=[
                ft.TabBar(
                    tabs=[
                        ft.Tab(label="Carga"),
                        ft.Tab(label="Reps"),
                        ft.Tab(label="Volume"),
                    ]
                ),
            ]
        ),
    )

    grafico_linha = fch.LineChart(
        data_series=[],
        border=ft.Border.all(1, ft.Colors.GREY_200),
        left_axis=fch.ChartAxis(label_size=40, title=ft.Text("Valor"), title_size=20),
        bottom_axis=fch.ChartAxis(label_size=32, title=ft.Text("Tempo"), title_size=20),
        tooltip=fch.LineChartTooltip(bgcolor=ft.Colors.with_opacity(0.8, ft.Colors.BLUE_GREY)),
        min_y=0,
        expand=True,
    )

    def atualizar_grafico(e=None):
        if not dd_grafico_exercicio.value: return
        
        nome_ex = dd_grafico_exercicio.value
        tipo_idx = tabs_tipo_grafico.selected_index
        dados = db.ler_dados_grafico(nome_ex)
        
        if not dados:
            grafico_linha.data_series = []
            grafico_linha.update()
            return

        pontos = []
        labels_eixo_x = []
        maior_y = 0

        for i, item in enumerate(dados):
            data_str, peso_str, reps_str = item
            try:
                p = float(str(peso_str).replace(',', '.'))
                r = float(str(reps_str).replace(',', '.'))
            except: continue

            valor_y = p if tipo_idx == 0 else (r if tipo_idx == 1 else p * r)
            if valor_y > maior_y: maior_y = valor_y

            pontos.append(fch.LineChartDataPoint(i, valor_y, tooltip=f"{valor_y:.1f}"))
            
            try:
                lbl = datetime.datetime.strptime(data_str, "%Y-%m-%d %H:%M").strftime("%d/%m")
            except: lbl = ""
            labels_eixo_x.append(fch.ChartAxisLabel(value=i, label=ft.Text(lbl, size=10)))

        serie = fch.LineChartData(
            color=ft.Colors.BLUE if tipo_idx == 0 else (ft.Colors.GREEN if tipo_idx == 1 else ft.Colors.PURPLE),
            stroke_width=3,
            curved=True,
            rounded_stroke_cap=True,
            below_line_bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.BLUE),
            points=pontos
        )

        grafico_linha.data_series = [serie]
        grafico_linha.bottom_axis.labels = labels_eixo_x
        grafico_linha.max_y = (maior_y * 1.2) if maior_y > 0 else 10
        grafico_linha.update()

    def atualizar_dropdown():
        # MUDANÇA AQUI: Usa a nova função que retorna só nomes
        opcoes = db.ler_nomes_exercicios()
        dd_grafico_exercicio.options = [ft.dropdown.Option(x) for x in opcoes]
        try:
            dd_grafico_exercicio.update()
        except:
            pass  # Controle ainda não foi adicionado à página

    dd_grafico_exercicio.on_change = atualizar_grafico
    tabs_tipo_grafico.on_change = atualizar_grafico

    layout = ft.Container(
        padding=15,
        expand=True,
        content=ft.Column([
            ft.Text("Desempenho", size=20, weight="bold"),
            dd_grafico_exercicio,
            ft.Text("Métrica:", size=14, color="grey"),
            tabs_tipo_grafico,
            ft.Divider(),
            ft.Container(content=grafico_linha, height=300, padding=10, bgcolor=ft.Colors.SURFACE_BRIGHT, border_radius=10, shadow=ft.BoxShadow(blur_radius=5, color=ft.Colors.GREY_300)),
        ])
    )
    
    return layout, atualizar_dropdown