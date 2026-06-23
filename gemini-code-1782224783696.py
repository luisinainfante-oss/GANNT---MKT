import streamlit as st
import pandas as pd
from datetime import datetime
import io

# Configuración de página de la App Web
st.set_page_config(page_title="Fábrica de Gantt - Marketing", layout="wide")

# ==========================================
# DEFINE LAS IDENTIDADES DE MARCA
# ==========================================
ESTILOS_MARCAS = {
    "FULL_SPORT": {
        "bg_primary": "#000000", "accent_primary": "#FF00FF", "accent_secondary": "#00E5FF",
        "text_main": "#FFFFFF", "text_dim": "#8E8E93", "border_color": "#2C2C2E",
        "font_title": "'Urbanist'", "date_text_cls": "dark-text"
    },
    "VILLAVICENCIO": {
        "bg_primary": "#FFFFFF", "accent_primary": "#00A3E0", "accent_secondary": "#E4002B",
        "text_main": "#1C1C1E", "text_dim": "#636366", "border_color": "#E5E5EA",
        "font_title": "'Montserrat'", "date_text_cls": "light-text"
    },
    "VDS": {
        "bg_primary": "#0A192F", "accent_primary": "#00B4D8", "accent_secondary": "#FF8A7A",
        "text_main": "#F8F9FA", "text_dim": "#94A3B8", "border_color": "#1E293B",
        "font_title": "'Urbanist'", "date_text_cls": "dark-text"
    },
    "LEVITE": {
        "bg_primary": "#F4F9F4", "accent_primary": "#005A9C", "accent_secondary": "#A3E4D7",
        "text_main": "#1E3A1E", "text_dim": "#7A9A7A", "border_color": "#E0EBE0",
        "font_title": "'Montserrat'", "date_text_cls": "dark-text"
    }
}

st.title("🛠️ La Fábrica de Gantt de Marketing")
st.markdown("Pegá tu tabla de Excel, elegí tu marca y generá tu slide en segundos sin tocar una sola línea de código.")

# ==========================================
# PANEL LATERAL - CONFIGURACIÓN DE MARCA
# ==========================================
with st.sidebar:
    st.header("🎨 Personalización")
    marca = st.selectbox("Elegí la Marca:", list(ESTILOS_MARCAS.keys()))
    config = ESTILOS_MARCAS[marca]
    
    proyecto_tag = st.text_input("Subtítulo de la slide:", "CRONOGRAMA DE OPERACIONES 2026")
    titulo_slide = st.text_input("Título principal:", "Lanzamiento Estratégico de Campaña")

# ==========================================
# PANEL PRINCIPAL - CARGA DE DATOS DESDE EXCEL
# ==========================================
st.subheader("📋 Paso 1: Pegá tus celdas de Excel abajo")
st.caption("Tip: En Excel seleccioná las columnas correspondientes (sin títulos), copialas y pegalas acá abajo.")

data_input = st.text_area("Formato esperado: Tarea | Fecha Inicio | Fecha Fin | Tipo (barra o hito)", 
"""Fórmula Estabilidad 3M	01/04/2026	15/06/2026	barra
Fórmula Estabilidad 6M	15/04/2026	30/07/2026	barra
Inscripciones ANMAT	01/05/2026	15/08/2026	barra
Diseño de Etiquetas	10/06/2026	20/09/2026	barra
Launch Event	24/06/2026		hito""", height=200)

if st.button("🚀 Generar Diapositiva"):
    if data_input:
        try:
            # Procesar el texto copiado y pegado (separado por tabulaciones o comas)
            lines = [line.strip().split('\t') for line in data_input.strip().split('\n')]
            
            tareas_parsed = []
            hitos_parsed = []
            todas_las_fechas = []
            
            for line in lines:
                if len(line) < 2 or not line[0]:
                    continue
                
                name = line[0]
                tipo = line[3].lower() if len(line) > 3 else "barra"
                
                if "hito" in tipo:
                    fec = datetime.strptime(line[1].strip(), "%d/%m/%Y")
                    hitos_parsed.append({"name": name, "date": fec})
                    todas_las_fechas.append(fec)
                else:
                    ini = datetime.strptime(line[1].strip(), "%d/%m/%Y")
                    fin = datetime.strptime(line[2].strip(), "%d/%m/%Y")
                    # Alternamos colores lógicos para las barras de la marca
                    color_key = "color1" if len(tareas_parsed) % 2 == 0 else "color2"
                    tareas_parsed.append({"name": name, "start": ini, "end": fin, "color_key": color_key})
                    todas_las_fechas.extend([ini, fin])
            
            # Lógica de cálculo temporal de meses
            min_date, max_date = min(todas_las_fechas), max(todas_las_fechas)
            start_timeline = datetime(min_date.year, min_date.month, 1)
            end_timeline = datetime(max_date.year + 1, 1, 1) if max_date.month == 12 else datetime(max_date.year, max_date.month + 1, 1)
            total_days = (end_timeline - start_timeline).days
            
            meses_nombres = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
            meses_lista = []
            curr = start_timeline
            while curr < end_timeline:
                meses_lista.append((curr.year, curr.month))
                curr = datetime(curr.year + 1, 1, 1) if curr.month == 12 else datetime(curr.year, curr.month + 1, 1)
            
            total_months = len(meses_lista)
            header_months_html = "".join([f'<div style="flex: 1; font-size: 13px; font-weight: 600; color: {config["text_dim"]}; text-align: center; text-transform: uppercase; letter-spacing: 2px;">{meses_nombres[m[1]-1]} \'{str(m[0])[2:]}</div>' for m in meses_lista])
            
            # Generar barras dinámicas HTML
            rows_html = ""
            for t in tareas_parsed:
                left_pct = ((t["start"] - start_timeline).days / total_days) * 100
                width_pct = ((t["end"] - t["start"]).days / total_days) * 100
                txt_dates = f"{t['start'].strftime('%d/%m')} a {t['end'].strftime('%d/%m')}"
                bg_bar = config["accent_primary"] if t["color_key"] == "color1" else config["accent_secondary"]
                
                rows_html += f'''
                <div style="height: 38px; position: relative; margin-bottom: 24px; display: flex; align-items: center;">
                    <span style="position: absolute; top: -18px; left: {left_pct:.2f}%; font-size: 11px; font-weight: 600; color: {config["text_main"]}; text-transform: uppercase;">{t['name']}</span>
                    <div style="height: 18px; border-radius: 9px; position: absolute; left: {left_pct:.2f}%; width: {width_pct:.2f}%; background: {bg_bar}; box-shadow: 0 4px 10px rgba(0,0,0,0.2);">
                        <span style="position: absolute; right: 12px; font-size: 10px; font-weight: 600; line-height: 18px; color: {'#000000' if config['date_text_cls'] == 'dark-text' else '#FFFFFF'};">{txt_dates}</span>
                    </div>
                </div>'''
            
            # Generar hitos dinámicos HTML
            milestones_html = ""
            for h in hitos_parsed:
                left_pct = ((h["date"] - start_timeline).days / total_days) * 100
                milestones_html += f'''
                <div style="position: absolute; top: 0; bottom: -20px; left: {left_pct:.2f}%; width: 1px; border-left: 2px dashed {config["accent_secondary"]}; display: flex; flex-direction: column; justify-content: flex-end; align-items: center;">
                    <div style="position: absolute; bottom: -50px; background: {config["bg_primary"]}; border: 1px solid {config["border_color"]}; padding: 6px 12px; border-radius: 4px; white-space: nowrap; text-align: center; box-shadow: 0 4px 12px rgba(0,0,0,0.15);">
                        <span style="font-size: 10px; font-weight: 600; text-transform: uppercase; display: block; color: {config["text_main"]};">{h['name']}</span>
                        <span style="font-size: 9px; color: {config["text_dim"]}; display: block; margin-top: 2px;">{h['date'].strftime('%d/%m/%Y')}</span>
                    </div>
                </div>'''
            
            # Inyección en contenedor final con las proporciones fijas 16:9
            html_slide = f"""
            <div style="width: 100%; max-width: 1100px; aspect-ratio: 16/9; background-color: {config["bg_primary"]}; padding: 50px; display: flex; flex-direction: column; justify-content: space-between; border: 1px solid {config["border_color"]}; font-family: 'Inter', sans-serif; box-sizing: border-box; position: relative; margin: 0 auto;">
                <div>
                    <span style="color: {config["accent_primary"]}; font-size: 14px; font-weight: 600; text-transform: uppercase; letter-spacing: 3px; display: block; margin-bottom: 8px;">{proyecto_tag}</span>
                    <h1 style="font-family: {config["font_title"]}, sans-serif; font-size: 34px; font-weight: 700; color: {config["text_main"]}; text-transform: uppercase; margin: 0;">{titulo_slide}</h1>
                </div>
                <div style="flex-grow: 1; margin-top: 40px; display: flex; flex-direction: column; position: relative;">
                    <div style="display: flex; border-bottom: 2px solid {config["border_color"]}; padding-bottom: 12px;">
                        {header_months_html}
                    </div>
                    <div style="position: relative; flex-grow: 1; margin-top: 30px;">
                        {rows_html}
                        {milestones_html}
                    </div>
                </div>
                <div style="display: flex; justify-content: space-between; border-top: 1px solid {config["border_color"]}; padding-top: 20px; font-size: 11px; color: {config["text_dim"]}; letter-spacing: 1px;">
                    <span style="font-weight: 600; color: {config["text_main"]};">{marca.replace('_', ' ')} / CREATIVE & OPERATIONS</span>
                    <span>DIAPOSITIVA AUTOMATIZADA</span>
                </div>
            </div>
            """
            
            # Renderizado visual de la Slide en la página
            st.subheader("🖼️ Paso 2: Vista previa de tu Diapositiva")
            st.components.v1.html(html_slide, height=650)
            st.success("¡Slide generada con éxito! Podés sacarle una captura directa para tu PowerPoint usando la herramienta de recortes de tu computadora.")
            
        except Exception as e:
            st.error(f"Ocurrió un error al procesar las fechas. Asegurate de que tengan el formato DD/MM/AAAA. Detalles: {e}")