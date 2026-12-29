import json as js
import datetime as dt
import flet as ft
from pathlib import Path
import messagebox_flet as msg
import flet_charts as fch

PAGE = None
PERFIL_ABIERTO = None

DICC_NUEVO_PERFIL = {
    'ahorros': [],
    'deudas': {},
    'ahorros gastados': {},
    'gastos necesarios': {},
    'pagos': []
}

meses = [
    'enero', 'febrero', 'marzo', 'abril', 'mayo',
    'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'
]

dicc_meses = {
    "enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "abri": 4,
    "mayo": 5, "junio": 6, "julio": 7, "agosto": 8,
    "septiembre": 9, "setiembre": 9, "octubre": 10,
    "noviembre": 11, "diciembre": 12,
}

#funciones------------------------------------------------------------------------------------

def es_num_positivo(num):
    try:
        num = float(num)

        if num > 0:
            return True

        return False

    except:
        return False

def ruta_archivo(nombre_archivo):
    carpeta = Path.home() / "administrar_salario_medio"
    carpeta.mkdir(exist_ok=True)
    return str(carpeta / nombre_archivo)

def contenedor(ct, ah=None, at=1, bd=ft.Border.all(2, '#1e1e1e')):
    if ah == None:
        return ft.Container(
            content=ct,
            border_radius=12,
            border=bd,
            clip_behavior=ft.ClipBehavior.HARD_EDGE
        )

    return ft.Container(
        content=ct,
        width=ah,
        height=at,
        border=bd,
        clip_behavior=ft.ClipBehavior.HARD_EDGE,
        border_radius=12
    )

def columna(ct):
    return ft.Column(
        controls=ct
    )

def row(ct, wrp=False):
    return ft.Row(
        controls=ct,
        wrap=wrp
    )

def btn(ct, click):
    return ft.Button(
        content=ct,
        on_click=click,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=12),
            side=ft.BorderSide(2, '#303030'),
            color='#ffffff',
            bgcolor={
                ft.ControlState.HOVERED: '#303030',
                ft.ControlState.DEFAULT: '#1e1e1e'
            },
        )
    )

def entrada():
    return ft.TextField(
        value='',
        width=80,
        height=30,
        color='#000000',
        bgcolor='#ffffff'
    )

def leer_perfiles(cual='todos'):
    try:
        with open(ruta_archivo('perfiles.json'), 'r', encoding='utf-8')as j:

           pf = js.load(j)

        if cual == 'todos':
           return pf

        else:
           return pf[cual]

    except:
        return {}

def caja_historial():
    return ft.Container(
        content=ft.Column(
            scroll=ft.ScrollMode.AUTO,
            controls=[]
        ),
        width=500,
        height=500,
        border_radius=12,
        border=ft.Border.all(2, '1e1e1e'),
        bgcolor='#303030',
    )

def texto(ct, sz=18):
    return ft.Text(
        value=ct,
        color='#ffffff',
        size=sz
    )

def guardar_pf(pf):
    with open(ruta_archivo('perfiles.json'), 'w', encoding='utf-8')as k:
        js.dump(pf, k, indent=4, ensure_ascii=False)

async def añadir_perfil():
    pf = leer_perfiles()

    nuevo_pf = entrada_nombre_nuevo_perfil.value

    if nuevo_pf == '':
        await msg.showwarning(PAGE, 'no puedes hacer esto', 'escribe el nombre')
        return

    if nuevo_pf in pf.keys():
        await msg.showwarning(PAGE, 'no puedes hacer esto', 'este nombre ya esta registrado')
        return

    pf[nuevo_pf] = DICC_NUEVO_PERFIL

    guardar_pf(pf)
    modificar_visibilidad_cntrl(list_cntrols_crear_perfil, visible=True)
    poner_btn_perfiles()

def abrir_perfil(name):
    global PERFIL_ABIERTO

    contenedor_pag_principal.visible = False
    contenedor_perfil.visible = True

    row_historial.controls.clear()
    row_arriba_contenedor_perfil.controls.clear()

    row_arriba_contenedor_perfil.controls.append(btn_cerrar_pf)
    row_arriba_contenedor_perfil.controls.append(btn_abrir_panel)

    for caja in list_solo_cajas_historial:
        caja.content.controls.clear()

    PERFIL_ABIERTO = name

    pf = leer_perfiles(name)

    for na, cntrol, btn in list_cajas_historial:
        row_historial.controls.append(
            columna(
                ct=[
                    texto(
                        ct=f'{na}'
                    ),
                    cntrol,
                    btn
                ]
            )
        )

    for dicc in pf['ahorros']:
        fdr = dicc['fdr']
        cantidad = dicc['cantidad']

        caja_ahorros.content.controls.append(texto(ct=f'fecha de registro: {fdr}, cantidad: {cantidad}'))

    for dicc in pf['pagos']:
        fdr = dicc['fdr']
        cantidad = dicc['cantidad']

        caja_pagos_recibidos.content.controls.append(texto(ct=f'fecha de registro: {fdr}, cantidad: {cantidad}'))

    for deuda, lista in pf['deudas'].items():
        for info in lista:
            nombre = deuda
            fdr = info['fdr']
            pagar = info['pagar']

            caja_deudas.content.controls.append(texto(ct=f'{nombre}: fecha de registro: {fdr}, quedan por pagar: {pagar}'))

    for cosa, lista in pf['ahorros gastados'].items():
        for info in lista:
            fdr = info['fdr']
            pagar = info['pagar']

            caja_gastos_ahorros.content.controls.append(texto(ct=f'{cosa}, fecha de registro: {fdr}, total: {pagar}'))

    for cosa, lista in pf['gastos necesarios'].items():
        for info in lista:
            fdr = info['fdr']
            pagar = info['pagar']

            caja_cosas_necesarias.content.controls.append(texto(ct=f'{cosa}, fecha de registro: {fdr}, total: {pagar}'))

async def guardar_historial(listt):
    row_arriba_contenedor_perfil.controls.clear()

    variable = entrada_variable.value
    valor = entrada_valor.value

    if not es_num_positivo(valor):
        await msg.showwarning(
            PAGE,
            'no puedes hacer esto',
            'el valor tiene que ser numero'
        )
        return

    pf = leer_perfiles()

    mes = meses[dt.date.today().month - 1]
    dia = dt.date.today().day
    año = dt.date.today().year

    fdr = f'{dia}/{mes}/{año}'

    lugar = pf[PERFIL_ABIERTO][listt[0]]

    if isinstance(lugar, list):
        lugar.append({'fdr': fdr, 'cantidad': float(valor)})

    else:
        lugar[variable] = []
        destino = lugar[variable]

        destino.append({'fdr': fdr, 'pagar': float(valor)})

    guardar_pf(pf)
    abrir_perfil(PERFIL_ABIERTO)

def cerrar_perfil():
    global PERFIL_ABIERTO

    contenedor_pag_principal.visible = True
    contenedor_perfil.visible = False
    contenedor_panel.visible = False

    PERFIL_ABIERTO = None

async def modificar_historial(list):

    if len(row_arriba_contenedor_perfil.controls) > 2:
        await msg.showwarning(
            PAGE,
            'no puedes hacer esto',
            'termina de registrar primero'
        )

    if len(list) == 2:

        row_arriba_contenedor_perfil.controls.append(texto(ct=list[1]))
        row_arriba_contenedor_perfil.controls.append(entrada_valor)
        row_arriba_contenedor_perfil.controls.append(btn(ct='aceptar', click=lambda: guardar_historial(list)))
        row_arriba_contenedor_perfil.controls.append(btn(ct='cancelar', click=lambda: row_arriba_contenedor_perfil.controls.clear()))

        entrada_valor.visible = True

    else:
        row_arriba_contenedor_perfil.controls.append(texto(ct=list[1]))
        row_arriba_contenedor_perfil.controls.append(entrada_variable)
        row_arriba_contenedor_perfil.controls.append(texto(ct=list[2]))
        row_arriba_contenedor_perfil.controls.append(entrada_valor)
        row_arriba_contenedor_perfil.controls.append(btn(ct='aceptar', click=lambda: guardar_historial(list)))
        row_arriba_contenedor_perfil.controls.append(btn(ct='cancelar', click=lambda: row_arriba_contenedor_perfil.controls.clear()))
        
        
        entrada_valor.visible = True
        entrada_variable.visible = True

def mostrar_pag_perfil():
    contenedor_pag_principal.visible = False
    contenedor_panel.visible = False
    contenedor_perfil.visible = True

def sacar_color(valor, total):

    colores = [
    "#90EE90", "#92EC90", "#95E98F", "#97E78F", "#99E68F",
    "#9CE48F", "#9EE38F", "#A0E28F", "#A2E18E", "#A4E08E",
    "#A6DF8E", "#A9DC8E", "#ABD98D", "#ADD78D", "#AFD58D",
    "#B1D48D", "#B3D38C", "#B5D28C", "#B7D28C", "#B9D18C",
    "#BBD08C", "#BECE8B", "#C0CC8B", "#C2CA8B", "#C4C88A",
    "#C6C78A", "#C8C68A", "#CAC58A", "#CCC48A", "#CEC48A",
    "#D0C289", "#D2C089", "#D4BE89", "#D6BC89", "#D8BA88",
    "#DAB988", "#DCB988", "#DEB888", "#E0B788", "#E1B688",
    "#E3B487", "#E5B287", "#E7B087", "#E9AE87", "#EBAC86",
    "#EDA986", "#EFA686", "#F1A386", "#F3A086", "#FF7F7F"
    ]

    proporcion = valor / total if total else 0
    proporcion = max(0.0, min(1.0, proporcion))  # Limita entre 0 y 1
    idx = int(proporcion * (len(colores) - 1))
    return colores[idx]

def convertir_fecha(fecha):
    dia, mes, año = fecha.strip().lower().split('/')

    dia = int(dia)
    mes = dicc_meses[mes]
    año = int(año)

    return dt.date(año, mes, dia)

def convertir_fecha_a_texto(fecha: dt.date):
    dia = fecha.day
    mes = meses[fecha.month - 1]
    año = fecha.year

    return f'{dia}/{mes}/{año}'

def abrir_panel():
    contenedor_perfil.visible = False

    columna_panel.controls.clear()

    columna_panel.controls.append(btn(ct='atras', click=mostrar_pag_perfil))

    pf = leer_perfiles(PERFIL_ABIERTO)

    suma_pagos = 0

    for dicc in pf['pagos']:
        cantidad = dicc['cantidad']

        suma_pagos += cantidad

    sum_ahorros = 0

    for dicc in pf['ahorros']:
        cantidad = dicc['cantidad']

        sum_ahorros += cantidad

    sum_deudas = 0

    for lista in pf['deudas'].values():
        for dicc in lista:
            total = dicc['pagar']

            sum_deudas += total

    sum_gastos_necesarios = 0

    for lista in pf['gastos necesarios'].values():
        for dicc in lista:
            total = dicc['pagar']

            sum_gastos_necesarios += total

    libre = suma_pagos - sum_ahorros - sum_deudas - sum_gastos_necesarios

    datos = [
        ('ahorros', sum_ahorros, sacar_color(sum_ahorros, suma_pagos)),
        ('deudas', sum_deudas, sacar_color(sum_deudas, suma_pagos)),
        ('gastos necesarios', sum_gastos_necesarios, sacar_color(sum_gastos_necesarios, suma_pagos)),
        ('libre', libre, '#87CEEB')
    ]

    def al_interactuar(e: fch.PieChartEvent):
        for i, seccion in enumerate(grafica_circular.sections):
            seccion.radius = 160 if i == e.section_index else 150
        grafica_circular.update()

    grafica_circular = fch.PieChart(
        sections_space=10,
        center_space_radius=0,
        start_degree_offset=90,
        on_event=al_interactuar,
        expand=False,
        sections=[
            fch.PieChartSection(
                value=valor,
                title=f'{cosa}: {valor / suma_pagos:.0%}' if suma_pagos else cosa,
                title_style=ft.TextStyle(color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD),
                color=color,
                radius=150
            )
            for cosa, valor, color in datos 
        ]
    )

    columna_grafica_circular = columna(
        ct=[
            ft.Container(content=grafica_circular, width=340, height=340),
            texto(ct='el 100% es el saldo total registrado')
        ]
    )

    if suma_pagos:
        columna_panel.controls.append(columna_grafica_circular)
    else:
        columna_panel.controls.append(texto(ct='todavía no hay pagos recibidos'))

    gastos_por_dia = {}
    ahorros = {}

    for lista in pf['ahorros gastados'].values():
        for dicc in lista:
            fecha = convertir_fecha(dicc['fdr'])
            gastos_por_dia[fecha] = gastos_por_dia.get(fecha, 0) + dicc['pagar']

    for dicc in pf['ahorros']:
        fecha = convertir_fecha(dicc['fdr'])
        ahorros[fecha] = ahorros.get(fecha, 0) + dicc['cantidad']
        

    if not gastos_por_dia and not ahorros:
        columna_panel.controls.append(texto(ct='todavía no hay ahorros ni ahorros gastados'))

    else:
        # las dos líneas comparten el mismo día 0
        fechas = sorted(set(gastos_por_dia) | set(ahorros))
        inicio = fechas[0]
        ultimo_dia = (fechas[-1] - inicio).days
        separacion = max(1, ultimo_dia / 6)

        etiquetas = []
        ultimo = None

        for f in fechas:
            d = (f - inicio).days

            if ultimo is None or d - ultimo >= separacion:
                etiquetas.append(
                    fch.ChartAxisLabel(value=d, label=ft.Text(f.strftime('%d/%m/%y'), size=12))
                )
                ultimo = d

        def crear_linea(datos_por_dia, color):
            return fch.LineChartData(
                curved=True,
                prevent_curve_over_shooting=True,
                color=color,
                stroke_width=4,
                point=True,
                points=[
                    fch.LineChartDataPoint((f - inicio).days, datos_por_dia[f])
                    for f in sorted(datos_por_dia)
                ]
            )

        lineas = []

        if gastos_por_dia:
            lineas.append(crear_linea(gastos_por_dia, ft.Colors.BLUE))

        if ahorros:
            lineas.append(crear_linea(ahorros, ft.Colors.RED))

        grafica_ahorros = fch.LineChart(
            data_series=lineas,
            min_x=0,
            max_x=max(ultimo_dia, 1),
            min_y=0,
            max_y=max([*gastos_por_dia.values(), *ahorros.values()]) * 1.1,
            bottom_axis=fch.ChartAxis(labels=etiquetas, label_size=32),
            left_axis=fch.ChartAxis(label_size=60),
            expand=True
        )

        # tamaño real de la gráfica: más grande que el espacio visible
        ancho_grafica = max(800, ultimo_dia * 20)
        alto_grafica = 500

        scroll_vertical = ft.Column(
            controls=[
                ft.Container(content=grafica_ahorros, width=ancho_grafica, height=alto_grafica)
            ],
            height=350,
            scroll=ft.ScrollMode.AUTO
        )

        scroll_horizontal = ft.Row(
            controls=[scroll_vertical],
            width=400,
            height=350,
            scroll=ft.ScrollMode.AUTO
        )

        # espacio visible: lo que se sale queda oculto
        columna_panel.controls.append(contenedor(ct=scroll_horizontal, ah=404, at=354))

    contenedor_panel.visible = True

def poner_btn_perfiles():
    pf = leer_perfiles()

    row_botones_perfiles.controls.clear()

    for name in pf.keys():
        row_botones_perfiles.controls.append(btn(ct=name, click=lambda: abrir_perfil(name)))

def modificar_visibilidad_cntrl(list, visible):
    for cntl in list:
        cntl.visible = visible

        if isinstance(cntl, ft.TextField):
            cntl.value = ''

#visual-----------------------------------------------------------------------------------------

row_botones_perfiles = row(
    ct=[],
    wrp=True
)

#entradas-------------
entrada_nombre_nuevo_perfil = entrada()
entrada_nombre_nuevo_perfil.visible = False
btn_aceptar = btn(ct='aceptar', click=añadir_perfil)
btn_aceptar.visible = False
btn_cancelar = btn(ct='cancelar', click=lambda: modificar_visibilidad_cntrl(list_cntrols_crear_perfil, visible=False))
btn_cancelar.visible = False

list_cntrols_crear_perfil = [entrada_nombre_nuevo_perfil, btn_aceptar, btn_cancelar]

caja_deudas = caja_historial()
caja_ahorros = caja_historial()
caja_gastos_ahorros = caja_historial()
caja_cosas_necesarias = caja_historial()
caja_pagos_recibidos = caja_historial()

row_historial = ft.Row(
    controls=[],
    scroll=ft.ScrollMode.AUTO
)

entrada_variable = entrada()
entrada_valor = entrada()
entrada_valor.visible = False
entrada_valor.visible = False

list_solo_cajas_historial = [
    caja_deudas, caja_ahorros, caja_gastos_ahorros, caja_cosas_necesarias, caja_pagos_recibidos
]

list_cajas_historial = [
    ('deudas', caja_deudas, btn(ct='registrar', click=lambda: modificar_historial(['deudas', 'deuda', 'total']))),
    ('ahorros', caja_ahorros, btn(ct='registrar', click=lambda: modificar_historial(['ahorros', 'cantidad ahorrada']))),
    ('ahorros gastados', caja_gastos_ahorros, btn(ct='registrar', click=lambda: modificar_historial(['ahorros gastados', '¿en que?', 'gastado']))),
    ('gastos necesarios', caja_cosas_necesarias, btn(ct='registrar', click=lambda: modificar_historial(['gastos necesarios', 'cosa', 'costo']))),
    ('pagos recibidos', caja_pagos_recibidos, btn(ct='registrar', click=lambda:modificar_historial(['pagos', 'cantidad'])))
]

contenedor_pag_principal = contenedor(
    ct=columna(
        ct=[
            row(
                ct=[
                btn(ct='añadir perfil', click=lambda: modificar_visibilidad_cntrl(list_cntrols_crear_perfil, visible=True)),
                entrada_nombre_nuevo_perfil, btn_aceptar, btn_cancelar
                ]
            ),
            row_botones_perfiles
        ]
    ),
    bd=None
)

btn_cerrar_pf = btn(ct='cerrar perfil', click=cerrar_perfil)
btn_abrir_panel = btn(ct='abrir panel', click=abrir_panel)

row_arriba_contenedor_perfil = row(ct=[])

contenedor_perfil = contenedor(
    ct=columna(
        ct=[
            row_arriba_contenedor_perfil,
            row_historial
        ]
    ),
    bd=None
)
contenedor_perfil.visible = False

columna_panel = columna(ct=[])

contenedor_panel = contenedor(columna_panel, bd=None)
contenedor_panel.visible = False

def main(page: ft.Page):
    global PAGE

    page.title = 'administrar salario medio'
    page.window.width = 1280
    page.window.height = 720
    page.window.resizable = False
    page.scroll = ft.ScrollMode.AUTO

    page.add(contenedor_pag_principal, contenedor_perfil, contenedor_panel)

    PAGE = page

poner_btn_perfiles()

ft.run(main)