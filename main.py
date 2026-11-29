"""
Dashboard de Desarrollo Sostenible y Economía Real - Versión interactiva (Plotly)
Descarga datos reales de la API del Banco Mundial y genera un dashboard HTML
interactivo (zoom, pan, hover con valores exactos) que se puede abrir en
cualquier navegador sin necesidad de tener Python instalado.
"""

import os
import time
import webbrowser
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util import Retry
from plotly.subplots import make_subplots
import plotly.graph_objects as go

# -------------------------------------------------------------------------
# CONFIGURACIÓN: País y Rango de Años
# -------------------------------------------------------------------------
PAIS = "CN"
EDAD_JUBILACION_REF = 64  # Ajustable según el país (ej. Francia = 64)
ANIO_INICIO = 2000
ANIO_FIN = 2025

# Definir la ruta de la carpeta y del archivo de manera limpia
CARPETA_SALIDA = "estudios/v1"
NOMBRE_ARCHIVO = f"{PAIS}({str(ANIO_INICIO)[-2:]}-{str(ANIO_FIN)[-2:]}).html"
ARCHIVO_SALIDA = os.path.join(CARPETA_SALIDA, NOMBRE_ARCHIVO)

print(f"Archivo Salida: '{ARCHIVO_SALIDA}'")

# Definición de indicadores principales
INDICADORES = {
    "PIB_Nominal_per_capita": "NY.GDP.PCAP.PP.CD",
    "IPC": "FP.CPI.TOTL",
    "Tasa_Desempleo": "SL.UEM.TOTL.ZS",
    "Gini": "SI.POV.GINI",
    "Consumo_En_renovable": "EG.FEC.RNEW.ZS",
    "Gasto_Salud": "SH.XPD.CHEX.GD.ZS",
    "Deuda_Gobierno": "GC.DOD.TOTL.GD.ZS",
    "PIB_Total_PPA": "NY.GDP.MKTP.PP.CD",
    "Poblacion_Total": "SP.POP.TOTL",
    "Gasto_gob_Central": "GC.XPN.TOTL.GD.ZS",
    "Reservas_totales": "FI.RES.TOTL.CD",
    "Muertes_trafico": "SH.STA.TRAF.P5",
    "Uso_Agua_Dulce": "ER.H2O.FWTL.ZS",   
    "Fuerza_Labor": "SL.TLF.TOTL.IN",
    "Quintil_5_Rico": "SI.DST.05TH.20",
    "Quintil_1_Pobre": "SI.DST.FRST.20",
    "Quintil_2_Pobre": "SI.DST.02ND.20",
    "Decil_10_Rico": "SI.DST.10TH.10",
    "Esperanza_Vida": "SP.DYN.LE00.IN"
}

# Añadir dinámicamente las franjas de edad para Hombres y Mujeres
EDADES_WB = ["0004", "0509", "1014", "1519", "2024", "2529", "3034", "3539", "4044", "4549", "5054", "5559", "6064", "6569", "7074", "7579", "80UP"]
for edad in EDADES_WB:
    INDICADORES[f"Hombres_{edad}"] = f"SP.POP.{edad}.MA.5Y"
    INDICADORES[f"Mujeres_{edad}"] = f"SP.POP.{edad}.FE.5Y"

MARCADOR_PLOTLY = {
    "o": "circle", "x": "x", "^": "triangle-up",
    "s": "square", "d": "diamond", "p": "pentagon",
}

CONFIG_GRAFICAS = [
    {"columna": "PIB_Real_per_capita_Calculado", "titulo": "PIB Nominal vs Real (Espejismo Económico)", "ylabel": "Valor ($ PPA)", "tipo": "pib_doble", "color": "#8e44ad"},
    {"columna": "Tasa_Desempleo", "titulo": "Tasa de Desempleo Total", "ylabel": "Porcentaje (%)", "tipo": "linea", "color": "#c0392b", "marker": "x"},
    {"columna": "Inflacion_Anual", "titulo": "Tasa de Inflación Anual", "ylabel": "Porcentaje (%)", "tipo": "barra", "color": "#d35400"},
    {"columna": "Gini", "titulo": "Desigualdad de Ingresos (Gini)", "ylabel": "Índice (0-100)", "tipo": "linea", "color": "#f1c40f", "marker": "^"},
    {"columna": "S80_S20", "titulo": "Ratio de Desigualdad S80/S20", "ylabel": "Ratio (Veces)", "tipo": "linea", "color": "#e67e22", "marker": "o"},
    {"columna": "Palma_Ratio", "titulo": "Ratio de Palma (Top 10% / Bottom 40%)", "ylabel": "Ratio", "tipo": "linea", "color": "#e74c3c", "marker": "s"},
    {"columna": "Pareto_Alpha", "titulo": "Inclinación de Pareto (Alpha)", "ylabel": "Valor Coeficiente", "tipo": "linea", "color": "#9b59b6", "marker": "d"},
    {"columna": "Consumo_En_renovable", "titulo": "Consumo de Energía Renovable", "ylabel": "% del Consumo Total", "tipo": "linea", "color": "#2ecc71", "marker": "s"},
    {"columna": "Gasto_Salud", "titulo": "Gasto Público en Salud", "ylabel": "% del PIB", "tipo": "linea", "color": "#1abc9c", "marker": "d"},
    {"columna": "Deuda_Gobierno", "titulo": "Deuda del Gobierno Central", "ylabel": "% del PIB", "tipo": "barra", "color": "#34495e"},
    {"columna": "Diferencia_PIB_Porcentual", "titulo": "Desviación del PIB Real frente al Ideal", "ylabel": "Diferencia (%)", "tipo": "desviacion_area", "color": "#d35400"},
    {"columna": "Gasto_gob_Central", "titulo": "Gasto Operativo del Estado", "ylabel": "% del PIB", "tipo": "linea", "color": "#2980b9", "marker": "p"},
    {"columna": "Reservas_totales", "titulo": "Reservas totales", "ylabel": "US $", "tipo": "linea", "color": "#c9938f"},
    {"columna": "Muertes_trafico", "titulo": "Muertes de tráfico", "ylabel": "nº per 100k population", "tipo": "barra", "color": "#de9e14"},
    {"columna": "Uso_Agua_Dulce", "titulo": "Consumo de agua dulce", "ylabel": "% de recursos internos", "tipo": "linea", "color": "#de9e14"},
    {"columna": "Fuerza_Labor", "titulo": "Mano de obra", "ylabel": "Nº Personas", "tipo": "linea", "color": "#750570"},
    {"columna": "piramide", "titulo": "Demografía: Pirámide, Esperanza de Vida y Jubilación", "ylabel": "Edad", "tipo": "piramide", "color": None},
]


def configurar_sesion_con_reintentos():
    sesion = requests.Session()
    reintentos = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
    )
    adaptador = HTTPAdapter(max_retries=reintentos)
    sesion.mount("http://", adaptador)
    sesion.mount("https://", adaptador)
    return sesion


def descargar_datos_bm(sesion, pais, indicador_id, nombre_columna, intentos_manual=2):
    url = f"https://api.worldbank.org/v2/country/{pais}/indicator/{indicador_id}?date={ANIO_INICIO}:{ANIO_FIN}&format=json&per_page=1000"

    for intento in range(intentos_manual + 1):
        try:
            respuesta = sesion.get(url, timeout=40)
            if respuesta.status_code == 200:
                json_datos = respuesta.json()
                if len(json_datos) > 1 and json_datos[1] is not None:
                    registros = []
                    for item in json_datos[1]:
                        val = item["value"]
                        registros.append({"Año": int(item["date"]), nombre_columna: val})
                    return pd.DataFrame(registros)
            break  
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
            if intento < intentos_manual:
                time.sleep(2)
                continue
        except Exception:
            break

    return pd.DataFrame(columns=["Año", nombre_columna])


def descargar_todos_los_indicadores(pais):
    print(f"Conectando al Banco Mundial para extraer datos reales de {pais}...")
    sesion_bm = configurar_sesion_con_reintentos()
    df_final = pd.DataFrame({"Año": list(range(ANIO_INICIO, ANIO_FIN + 1))})

    total = len(INDICADORES)
    for i, (nombre, indicador_id) in enumerate(INDICADORES.items(), start=1):
        print(f"   [{i}/{total}] Descargando {nombre}...")
        df_indicador = descargar_datos_bm(sesion_bm, pais, indicador_id, nombre)
        if not df_indicador.empty:
            df_final = pd.merge(df_final, df_indicador, on="Año", how="left")
        else:
            df_final[nombre] = None
        time.sleep(0.4)  

    df_final = df_final.sort_values(by="Año").reset_index(drop=True)
    return df_final


def procesar_datos(df_final):
    columnas_requeridas = ["PIB_Nominal_per_capita", "IPC", "PIB_Total_PPA", "Poblacion_Total"]
    if not all(col in df_final.columns for col in columnas_requeridas) or df_final["IPC"].isnull().all():
        return None

    for col in INDICADORES.keys():
        if col in df_final.columns:
            df_final[col] = pd.to_numeric(df_final[col], errors="coerce")

    df_final["IPC"] = df_final["IPC"].ffill().bfill()
    df_final["PIB_Nominal_per_capita"] = df_final["PIB_Nominal_per_capita"].ffill().bfill()
    df_final["PIB_Total_PPA"] = df_final["PIB_Total_PPA"].ffill().bfill()
    df_final["Poblacion_Total"] = df_final["Poblacion_Total"].ffill().bfill()

    # Inflación Anual
    df_final["Inflacion_Anual"] = df_final["IPC"].pct_change(fill_method=None) * 100
    
    # Cálculo del PIB Real
    fila_2010 = df_final.loc[df_final["Año"] == 2010, "IPC"]
    if not fila_2010.empty and pd.notna(fila_2010.values[0]):
        ipc_base = fila_2010.values[0]
    else:
        ipc_base = df_final["IPC"].dropna().iloc[0]

    df_final["PIB_Real_per_capita_Calculado"] = (df_final["PIB_Nominal_per_capita"] / df_final["IPC"]) * ipc_base
    
    df_final["PIB_Ideal_per_capita"] = df_final["PIB_Total_PPA"] / df_final["Poblacion_Total"]
    df_final["Diferencia_PIB_Porcentual"] = (
        ((df_final["PIB_Real_per_capita_Calculado"] - df_final["PIB_Ideal_per_capita"]) / df_final["PIB_Ideal_per_capita"]) * 100
    )

    if "Quintil_5_Rico" in df_final.columns and "Quintil_1_Pobre" in df_final.columns:
        df_final["S80_S20"] = df_final["Quintil_5_Rico"] / df_final["Quintil_1_Pobre"]

    if all(c in df_final.columns for c in ["Decil_10_Rico", "Quintil_1_Pobre", "Quintil_2_Pobre"]):
        df_final["Palma_Ratio"] = df_final["Decil_10_Rico"] / (df_final["Quintil_1_Pobre"] + df_final["Quintil_2_Pobre"])

    if "Gini" in df_final.columns:
        gini_decimal = df_final["Gini"] / 100
        df_final["Pareto_Alpha"] = (1 + gini_decimal) / (2 * gini_decimal)

    return df_final


def construir_dashboard(df_final, pais):
    n = len(CONFIG_GRAFICAS)
    cols = 2
    rows = (n + 1) // 2

    titulos = [f"{i + 1}. {cfg['titulo']}" for i, cfg in enumerate(CONFIG_GRAFICAS)]
    fig = make_subplots(
        rows=rows, cols=cols,
        subplot_titles=titulos,
        vertical_spacing=0.05, horizontal_spacing=0.09,
    )

    for i, cfg in enumerate(CONFIG_GRAFICAS):
        row = i // cols + 1
        col_pos = i % cols + 1
        columna = cfg["columna"]
        color = cfg["color"]
        tipo = cfg["tipo"]

        datos_ok = columna in df_final.columns and df_final[columna].notna().any()
        
        if tipo == "piramide":
            datos_ok = "Hombres_0004" in df_final.columns and not df_final["Hombres_0004"].dropna().empty

        xref_val = "x domain" if i == 0 else f"x{i+1} domain"
        yref_val = "y domain" if i == 0 else f"y{i+1} domain"

        if not datos_ok:
            fig.add_annotation(
                text="Datos no disponibles para este país/rango",
                x=0.5, y=0.5, xref=xref_val, yref=yref_val,
                row=row, col=col_pos,
                showarrow=False, font=dict(color="crimson", size=12, family="Arial Black"),
            )
        elif tipo == "linea":
            ratios_calculados = ["S80_S20", "Palma_Ratio", "Pareto_Alpha", "Diferencia_PIB_Porcentual", "Gini"]
            if columna in ratios_calculados:
                valores = df_final[columna].astype(float)
            else:
                valores = df_final[columna].astype(float).interpolate(method="linear")

            fig.add_trace(
                go.Scatter(
                    x=df_final["Año"], y=valores, mode="lines+markers",
                    line=dict(color=color, width=2.2),
                    marker=dict(symbol=MARCADOR_PLOTLY.get(cfg.get("marker", "o"), "circle"), size=6),
                    name=cfg["titulo"], showlegend=False,
                    hovertemplate="Año %{x}<br>Valor: %{y:.2f}<extra></extra>",
                    connectgaps=False,
                ),
                row=row, col=col_pos,
            )
        elif tipo == "barra":
            df_barras = df_final[["Año", columna]].dropna()
            fig.add_trace(
                go.Bar(
                    x=df_barras["Año"], y=df_barras[columna].astype(float),
                    marker_color=color, opacity=0.8, showlegend=False,
                    hovertemplate="Año %{x}<br>Valor: %{y:.2f}<extra></extra>",
                ),
                row=row, col=col_pos,
            )
            if columna == "Inflacion_Anual":
                fig.add_hline(y=0, line_color="black", line_width=1, row=row, col=col_pos)
        elif tipo == "pib_doble":
            valores = df_final[columna].astype(float).interpolate(method="linear")
            nominal = df_final["PIB_Nominal_per_capita"].astype(float).interpolate(method="linear")
            fig.add_trace(
                go.Scatter(
                    x=df_final["Año"], y=nominal, mode="lines",
                    line=dict(color="#27ae60", width=2, dash="dash"), opacity=0.7,
                    name="PIB per cápita Nominal", showlegend=True,
                    hovertemplate="Año %{x}<br>Nominal: %{y:.2f}<extra></extra>",
                ),
                row=row, col=col_pos,
            )
            fig.add_trace(
                go.Scatter(
                    x=df_final["Año"], y=valores, mode="lines+markers",
                    line=dict(color=color, width=2.4),
                    name="PIB per cápita Real ($ PPA)", showlegend=True,
                    hovertemplate="Año %{x}<br>Real: %{y:.2f}<extra></extra>",
                ),
                row=row, col=col_pos,
            )
        elif tipo == "desviacion_area":
            valores = df_final[columna].astype(float).interpolate(method="linear")
            pos = valores.where(valores >= 0)
            neg = valores.where(valores < 0)
            fig.add_trace(
                go.Scatter(x=df_final["Año"], y=pos, fill="tozeroy", mode="none",
                           fillcolor="rgba(0,150,0,0.15)", showlegend=False, hoverinfo="skip"),
                row=row, col=col_pos,
            )
            fig.add_trace(
                go.Scatter(x=df_final["Año"], y=neg, fill="tozeroy", mode="none",
                           fillcolor="rgba(200,0,0,0.15)", showlegend=False, hoverinfo="skip"),
                row=row, col=col_pos,
            )
            fig.add_trace(
                go.Scatter(
                    x=df_final["Año"], y=valores, mode="lines+markers",
                    line=dict(color=color, width=2.2), showlegend=False,
                    hovertemplate="Año %{x}<br>Desviación: %{y:.2f}%<extra></extra>",
                ),
                row=row, col=col_pos,
            )
            fig.add_hline(y=0, line_color="black", line_dash="dash", line_width=1, row=row, col=col_pos)
            
        elif tipo == "piramide":
            ultimo_ano_idx = df_final["Hombres_0004"].last_valid_index()
            datos_ano = df_final.loc[ultimo_ano_idx]
            ano_str = int(datos_ano["Año"])
            
            esp_vida = 80
            if "Esperanza_Vida" in df_final.columns and not df_final["Esperanza_Vida"].dropna().empty:
                esp_vida = df_final["Esperanza_Vida"].dropna().iloc[-1]
            
            edades_mid = [2, 7, 12, 17, 22, 27, 32, 37, 42, 47, 52, 57, 62, 67, 72, 77, 82]
            y_labels = ["0-4", "5-9", "10-14", "15-19", "20-24", "25-29", "30-34", "35-39", "40-44", "45-49", "50-54", "55-59", "60-64", "65-69", "70-74", "75-79", "80+"]
            
            hombres = [-datos_ano.get(f"Hombres_{e}", 0) for e in EDADES_WB]
            mujeres = [datos_ano.get(f"Mujeres_{e}", 0) for e in EDADES_WB]
            hombres_abs = [abs(h) for h in hombres]
            
            fig.add_trace(go.Bar(
                y=edades_mid, x=hombres, orientation='h', name='Hombres', 
                marker_color='#3498db', customdata=y_labels, hovertext=hombres_abs,
                hovertemplate="Edad: %{customdata}<br>Hombres: %{hovertext:,.0f}<extra></extra>"
            ), row=row, col=col_pos)
            
            fig.add_trace(go.Bar(
                y=edades_mid, x=mujeres, orientation='h', name='Mujeres', 
                marker_color='#e74c3c', customdata=y_labels, hovertext=mujeres,
                hovertemplate="Edad: %{customdata}<br>Mujeres: %{hovertext:,.0f}<extra></extra>"
            ), row=row, col=col_pos)

            fig.add_hline(y=esp_vida, line_dash="dash", line_color="#27ae60", line_width=2.5, 
                          annotation_text=f"Esp. Vida ({esp_vida:.1f})", annotation_position="top left", row=row, col=col_pos)
            fig.add_hline(y=EDAD_JUBILACION_REF, line_dash="dot", line_color="#8e44ad", line_width=2.5, 
                          annotation_text=f"Jubilación ({EDAD_JUBILACION_REF})", annotation_position="bottom right", row=row, col=col_pos)
            
            fig.layout.annotations[i].update(text=f"{i + 1}. {cfg['titulo']} (Foto de {ano_str})")
            fig.update_yaxes(title_text="Edad", tickvals=edades_mid, ticktext=y_labels, row=row, col=col_pos)

        if tipo == "piramide":
            fig.update_xaxes(title_text="Población", title_font=dict(size=10), row=row, col=col_pos)
        else:
            fig.update_xaxes(
                range=[ANIO_INICIO, ANIO_FIN], 
                title_text="Año", 
                title_font=dict(size=10), 
                dtick=5, 
                row=row, col=col_pos
            )
            
        if datos_ok and tipo != "piramide":
            fig.update_yaxes(title_text=cfg["ylabel"], title_font=dict(size=11), row=row, col=col_pos)

    fig.update_layout(
        title=dict(
            text=f"Dashboard de Desarrollo Sostenible y Economía Real ({pais})"
                 f"<br><sup>Datos extraídos de la API del Banco Mundial · pasa el cursor sobre cualquier punto para ver el valor exacto</sup>",
            x=0.5, xanchor="center", font=dict(size=22),
        ),
        height=380 * rows,
        autosize=True,
        template="plotly_white",
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="center", x=0.5),
        hovermode="x unified",
        margin=dict(t=140, b=40),
        font=dict(family="Arial, sans-serif"),
        barmode="relative"
    )
    fig.update_annotations(font_size=13)
    return fig


def main():
    df_final = descargar_todos_los_indicadores(PAIS)
    df_final = procesar_datos(df_final)

    if df_final is None:
        print("\n ERROR CRÍTICO: No se pudieron obtener los datos base necesarios. Vuelve a intentarlo.")
        return

    print("¡Procesamiento completado con éxito!")
    
    # Asegurar que el directorio de salida exista antes de guardar
    os.makedirs(CARPETA_SALIDA, exist_ok=True)
    
    fig = construir_dashboard(df_final, PAIS)
    fig.write_html(
        ARCHIVO_SALIDA,
        include_plotlyjs="cdn",
        config={"responsive": True, "displaylogo": False},
    )
    print(f"Dashboard interactivo guardado en: {ARCHIVO_SALIDA}")

    try:
        # Se pasa la ruta completa (ARCHIVO_SALIDA) y se convierte a absoluta por compatibilidad
        ruta_absoluta = os.path.abspath(ARCHIVO_SALIDA)
        webbrowser.open(f"file://{ruta_absoluta}")
    except Exception as e:
        print(f"No se pudo abrir el navegador automáticamente: {e}")


if __name__ == "__main__":
    main()
