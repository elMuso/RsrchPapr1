import json
import unicodedata
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import numpy as np
from scipy.stats import norm
from wordcloud import WordCloud
from collections import Counter

# Configuración de Alta Definición
sns.set_theme(style="whitegrid", palette="bright")
plt.rcParams['figure.figsize'] = (14, 8)
plt.rcParams['savefig.dpi'] = 200 # Calidad para impresión de paper
plt.rcParams['font.size'] = 12
# --- DICCIONARIO DE SOSPECHA: MARCADORES ESTRUCTURALES IA ---
IA_MARKERS_DB = {
    "Transiciones_LLM": [
        "en última instancia", "por otro lado", "en este sentido", "es fundamental destacar",
        "cabe resaltar", "no solo", "sino también", "en conclusión", "en resumen",
        "en consecuencia", "por lo tanto", "asimismo", "además", "no obstante",
        "en términos de", "con respecto a", "en relación con"
    ],
    "Adjetivacion_Vacia": [
        "integral", "holístico", "significativo", "crucial", "resiliente", "paradigmático",
        "transversal", "disruptivo", "robusto", "estratégico", "dinámico", "sostenible",
        "innovador", "optimización", "potencial", "esencial", "imperativo", "notable", 
        "relevancia", "exhaustivo", "complejo", "diversidad", "fomentar", "fortalecer", "implementar"
    ],
    "Estructuras_Humanizadas": [
        "es importante mencionar", "se puede afirmar que", "es vital entender", 
        "bajo esta perspectiva", "exploraremos", "analizaremos", "un papel fundamental",
        "un desafío clave", "amplia gama", "profundizar en", "en el ámbito de"
    ]
}

def normalize_text(text):
    """Elimina tildes y normaliza a minúsculas para comparaciones ciegas."""
    if not text: return ""
    # Normaliza a forma NFD para separar caracteres de tildes y luego filtra
    text = unicodedata.normalize('NFD', text)
    text = "".join([c for c in text if unicodedata.category(c) != 'Mn'])
    return text.lower()

def detect_ia_footprint(text):
    """Analiza la densidad de marcadores de IA ignorando tildes y mayúsculas."""
    if not text: return 0
    
    # Normalizamos el texto del paper una sola vez
    clean_content = normalize_text(text)
    matches = 0
    
    # Aplanamos la lista de marcadores y los normalizamos también
    total_list = [item for sublist in IA_MARKERS_DB.values() for item in sublist]
    
    for marker in total_list:
        clean_marker = normalize_text(marker)
        # Contamos cuántas veces aparece el marcador normalizado
        matches += clean_content.count(clean_marker)
    
    return matches

def generate_hyper_analysis(json_path):
    if not os.path.exists(json_path):
        print(f"Error fatal: El archivo {json_path} no existe.")
        return

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    rows = []
    section_rows = []
    word_trends = []

    for entry in data:
        meta = entry['metadata']
        doc_stats = entry['document_stats']
        # Usamos la 'era' definida en el nuevo JSON madre (PRE o POST)
        era_label = "Post-IA" if entry['era'] == "POST" else "Pre-IA"
        fecha = pd.to_datetime(meta['date'])
        with open(os.path.join("cleaned_jsons", entry['filename']), 'r', encoding='utf-8') as f_raw:
            raw_content = json.load(f_raw).get('content', '').lower()
        
        ia_count = detect_ia_footprint(raw_content)
        ia_density = (ia_count / doc_stats['word_count']) * 1000 if doc_stats['word_count'] > 0 else 0

        # Documento base
        base = {
            "Fecha": fecha,
            "Revista": meta['magazine'],
            "Univ": meta['univ'],
            "ID": entry['filename'],
            "Era": era_label,
            "IA_Score": ia_density,
            "TTR": doc_stats['complexity']['ttr'],
            "Std_Sent": doc_stats['complexity']['std_sent_len'],
            "Avg_Sent": doc_stats['complexity']['avg_sent_len'],
            "Words": doc_stats['word_count'],
            "Density": doc_stats['word_count'] / (doc_stats['sent_count'] if doc_stats['sent_count'] > 0 else 1)
        }

        rows.append(base)

        # Marcadores emergentes (Lógica de tendencia léxica)
        markers = doc_stats.get('emerging_markers', {}) # Ahora es dict
        for word, growth in markers.items():
            word_trends.append({
                "Fecha": fecha, 
                "Revista": meta['magazine'], 
                "Era": era_label, 
                "Palabra": word,
                "Incremento": growth # <--- Nuevo dato para el Heatmap
            })
        # Secciones (Análisis por compartimentos)
        for sec, stats in entry['sections'].items():
            if not stats: continue
            section_rows.append({
                **base,
                "Seccion": sec,
                "S_Words": stats['word_count'],
                "S_TTR": stats['complexity']['ttr'],
                "S_Std": stats['complexity']['std_sent_len'],
                "S_Rel_Size": (stats['word_count'] / doc_stats['word_count']) * 100 # % del total
            })

    df = pd.DataFrame(rows)
    df_sec = pd.DataFrame(section_rows)
    df_words = pd.DataFrame(word_trends) if word_trends else pd.DataFrame(columns=["Fecha", "Revista", "Era", "Palabra"])
    df['Era'] = df['Era'].str.replace(r'Pre-IA.*', 'Pre-IA', regex=True)
    df['Era'] = df['Era'].str.replace(r'Post-IA.*', 'Post-IA', regex=True)

    report_path = "REPORTE_TECNICO_FINAL.txt"
    f_report = open(report_path, "w", encoding="utf-8")
    f_report.write("="*90 + "\n")
    f_report.write("REPORTE MAESTRO INTEGRADO (DATOS + GRÁFICOS)\n")
    f_report.write("="*90 + "\n\n")

    # --- INFRAESTRUCTURA DE REPORTES ---
    output_dir = "REPORTES_DE_EVIDENCIA_IA"
    subdirs = ["Evolucion_Temporal", "Analisis_Secciones", "Nubes_Léxicas", "Correlaciones_Bingo", "Distribucion_Gral"]
    for d in subdirs: os.makedirs(os.path.join(output_dir, d), exist_ok=True)
    # --- BLOQUE 0: EVOLUCIÓN CON DATOS TEMPORALES EN TXT ---
    top_terms_data = []
    for entry in data:
        if 'top_terms' in entry['document_stats']:
            for t in entry['document_stats']['top_terms']:
                top_terms_data.append({
                    "Año": pd.to_datetime(entry['metadata']['date']).year,
                    "Fecha": pd.to_datetime(entry['metadata']['date']),
                    "Palabra": t['word'],
                    "Densidad": t['density'],
                    "Revista": entry['metadata']['magazine']
                })
    
    if top_terms_data:
        df_top_terms = pd.DataFrame(top_terms_data)
        for rev in df_top_terms['Revista'].unique():
            plt.figure(figsize=(14, 7))
            subset_rev = df_top_terms[df_top_terms['Revista'] == rev]
            
            # Identificar los top 8 términos históricos
            top_words = subset_rev.groupby('Palabra')['Densidad'].mean().nlargest(8).index
            data_to_plot = subset_rev[subset_rev['Palabra'].isin(top_words)].sort_values('Fecha')
            
            if not data_to_plot.empty:
                # Gráfico con puntos claros por año
                sns.lineplot(data=data_to_plot, x="Fecha", y="Densidad", hue="Palabra", marker="o", markersize=8)
                plt.axvline(pd.Timestamp('2022-11-30'), color='red', ls='--', linewidth=2, label='Hito ChatGPT')
                
                plt.title(f"Evolución Temporal de Densidad Léxica: {rev}", fontsize=16)
                plt.xlabel("Línea de Tiempo (Año)")
                plt.ylabel("Densidad de la Palabra (%)")
                plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
                plt.grid(True, alpha=0.3)
                plt.tight_layout()
                plt.savefig(f"{output_dir}/Evolucion_Temporal/TopTerms_{rev}.png")

                f_report.write(f"\n{'='*60}\n")
                f_report.write(f"EVOLUCIÓN ANUAL DE TÉRMINOS: {rev}\n")
                f_report.write(f"{'='*60}\n")
                
                evolucion_anual = data_to_plot.groupby(['Año', 'Palabra'])['Densidad'].mean().unstack()
                f_report.write(evolucion_anual.to_string())
                f_report.write("\n\n")
            plt.close()
    # --- BLOQUE 1: EVOLUCIÓN TEMPORAL (+ Gráficos) ---
    metrics = ["TTR", "Std_Sent", "Words", "Density", "Avg_Sent"]
    for m in metrics:
        plt.figure()
        sns.lineplot(data=df, x="Fecha", y=m, hue="Revista", marker="o", linewidth=3, errorbar=None)
        plt.axvline(pd.Timestamp('2022-11-30'), color='darkred', ls='--', alpha=0.8, label='Hito ChatGPT')
        plt.title(f"Metamorfosis de {m} (Métrica Global)", fontsize=16)
        plt.savefig(f"{output_dir}/Evolucion_Temporal/{m}_timeline.png")
        avg_pre = df[df['Era'].str.contains("Pre")][m].mean()
        avg_post = df[df['Era'].str.contains("Post")][m].mean()
        f_report.write(f"MÉTRICA: {m} | Media Pre: {avg_pre:.4f} | Media Post: {avg_post:.4f} | Delta: {avg_post-avg_pre:.4f}\n")
        f_report.write(f"DETALLE CRONOLÓGICO DE {m} (TABLA DE PUNTOS DEL GRÁFICO):\n")
        # Ordenamos por fecha para que el TXT siga la misma línea que el PNG
        puntos_grafico = df.sort_values("Fecha")[["Fecha", "Revista", m]]
        f_report.write(puntos_grafico.to_string(index=False))
        f_report.write("\n\n")

        plt.close()

    # --- BLOQUE 2: ANÁLISIS DE SECCIONES (Auditoría Detallada) ---
    f_report.write("2. AUDITORÍA DETALLADA POR SECCIONES DE LOS DOCUMENTOS\n")
    f_report.write("="*60 + "\n")

    for sec in df_sec['Seccion'].unique():
        sub = df_sec[df_sec['Seccion'] == sec]
        if len(sub) < 2: continue
        
        # --- 
        plt.figure(figsize=(10, 6))
        sns.boxplot(data=sub, x="Revista", y="S_Std", hue="Era", palette="Set2")
        plt.title(f"Sección: {sec} - Estabilidad Sintáctica (Std_Sent)", fontsize=14)
        plt.savefig(f"{output_dir}/Analisis_Secciones/{sec}_1_Variedad_Sintax.png")
        plt.close()

        # ---
        plt.figure(figsize=(10, 6))
        sns.lineplot(data=sub, x="Fecha", y="S_TTR", hue="Revista", marker="X", linewidth=2)
        plt.axvline(pd.Timestamp('2022-11-30'), color='darkred', ls='--', label='Hito ChatGPT')
        plt.title(f"Sección: {sec} - Evolución Riqueza Léxica (TTR)", fontsize=14)
        plt.savefig(f"{output_dir}/Analisis_Secciones/{sec}_2_TTR_Timeline.png")
        plt.close()

        # --- 
        plt.figure(figsize=(10, 6))
        sns.barplot(data=sub, x="Revista", y="S_Words", hue="Era", capsize=.1)
        plt.title(f"Sección: {sec} - Carga de Palabras (Words)", fontsize=14)
        plt.ylabel("Promedio de Palabras")
        plt.savefig(f"{output_dir}/Analisis_Secciones/{sec}_3_Volumen_Words.png")
        plt.close()

        # --- 
        plt.figure(figsize=(10, 6))
        # Si no tienes 'S_Density', usamos la relación TTR/Words como proxy o simplemente S_TTR en boxplot
        sns.violinplot(data=sub, x="Revista", y="S_TTR", hue="Era", split=True, inner="quart")
        plt.title(f"Sección: {sec} - Distribución de Densidad (TTR)", fontsize=14)
        plt.savefig(f"{output_dir}/Analisis_Secciones/{sec}_4_Distribucion_Riqueza.png")
        plt.close()
        # --- 
        plt.figure(figsize=(10, 6))
        sns.violinplot(data=sub, x="Revista", y="S_Std", hue="Era", split=True, inner="quart")
        plt.title(f"Sección: {sec} - Distribución de Estabilidad Sintáctica (Std)", fontsize=14)
        plt.savefig(f"{output_dir}/Analisis_Secciones/{sec}_4_Distribucion_Std.png")
        plt.close()
        # --- VOLCADO TOTAL DE DATOS AL REPORTE ---
        f_report.write(f"\n>>> SECCIÓN: {sec.upper()}\n")
        f_report.write(f"{'-'*len(sec)*2}\n")

        # Agregamos el cálculo de Densidad Relativa: (Palabras de Sección / Palabras Totales del Articulo) * 100
        sub['S_Density'] = (sub['S_Words'] / sub['Words']) * 100

        # 1. ESTADÍSTICOS DETALLADOS (Incluyendo Densidad)
        f_report.write("COMPARATIVA POR REVISTA Y ERA (DENSIDAD Y RIQUEZA):\n")
        revista_stats = sub.groupby(['Revista', 'Era'])[['S_Density', 'S_TTR', 'S_Std']].agg(['mean', 'std'])
        f_report.write(revista_stats.to_string())
        f_report.write("\n\n")

        # 2. ANÁLISIS DE VARIACIÓN (Deltas de Peso Relativo)
        f_report.write("VARIACIÓN DE PESO ESTRUCTURAL (Post-IA vs Pre-IA):\n")

        pivot_stats = sub.groupby(['Revista', 'Era'])[['S_Density', 'S_TTR']].mean().unstack()

        for revista in pivot_stats.index:
            try:
                # Obtenemos densidades por era
                d_pre = pivot_stats.loc[revista, ('S_Density', 'Pre-IA')]
                d_post = pivot_stats.loc[revista, ('S_Density', 'Post-IA')]
                
                # Variación de Riqueza
                t_pre = pivot_stats.loc[revista, ('S_TTR', 'Pre-IA')]
                t_post = pivot_stats.loc[revista, ('S_TTR', 'Post-IA')]
                
                diff_density = d_post - d_pre  # Diferencia en puntos porcentuales
                perc_ttr = ((t_post - t_pre) / t_pre) * 100

                f_report.write(f"Revista: {revista}\n")
                f_report.write(f"  * Cambio en Peso Relativo: {diff_density:+.2f}% del total del artículo.\n")
                f_report.write(f"  * Variación de Riqueza (TTR): {perc_ttr:+.2f}%.\n")
            except KeyError:
                f_report.write(f"Revista: {revista} (Datos insuficientes).\n")
        # 3. TABLA RESUMEN GLOBAL 
        f_report.write(f"\nTABLA RESUMEN GLOBAL: SECCIÓN {sec.upper()}\n")
        f_report.write("-" * 40 + "\n")
        
        global_stats = sub.groupby('Era').agg({
            'S_TTR': 'mean',
            'S_Std': 'mean',
            'S_Density': 'mean'
        })

        try:
            era_pre = 'Pre-IA'
            era_post = 'Post-IA'

            # Extraemos valores
            ttr_pre, ttr_post = global_stats.loc[era_pre, 'S_TTR'], global_stats.loc[era_post, 'S_TTR']
            std_pre, std_post = global_stats.loc[era_pre, 'S_Std'], global_stats.loc[era_post, 'S_Std']
            den_pre, den_post = global_stats.loc[era_pre, 'S_Density'], global_stats.loc[era_post, 'S_Density']

            def get_row(label, pre, post, is_perc=False):
                diff = post - pre
                chg = (diff / pre) * 100
                unit = "%" if is_perc else ""
                return f"{label:<25} | {pre:>10.4f}{unit} | {post:>10.4f}{unit} | {diff:>+10.4f} | {chg:>+7.2f}%"

            header = f"{'Métrica':<25} | {'Pre-IA':>10} | {'Post-IA':>10} | {'Diff':>10} | {'Cambio %':>8}"
            f_report.write(header + "\n")
            f_report.write("-" * len(header) + "\n")
            f_report.write(get_row("TTR (Riqueza)", ttr_pre, ttr_post) + "\n")
            f_report.write(get_row("Std (Sintaxis)", std_pre, std_post) + "\n")
            f_report.write(get_row("Peso Estructural", den_pre, den_post, True) + "\n")
            
        except KeyError:
            f_report.write("Error: No se encontraron datos para ambas eras en esta sección.\n")
        
        f_report.write("\n" + "="*80 + "\n")
        # TABLA COMPLETA DE DOCUMENTOS EN ESTA SECCIÓN
        f_report.write(f"DESGLOSE INDIVIDUAL DE DOCUMENTOS (Sección {sec}):\n")
        # Seleccionamos las columnas más relevantes para la auditoría de esta sección
        detallado_sec = sub.sort_values(["Era", "Fecha"])[
            ["ID", "Era", "Revista", "S_Words", "S_TTR", "S_Std", "S_Rel_Size"]
        ]
        # Renombramos para que el TXT sea más legible
        detallado_sec.columns = ["Archivo", "Era", "Rev", "Palabras", "TTR", "Var_Sintax", "%_del_Total"]
        f_report.write(detallado_sec.to_string(index=False))
        f_report.write("\n" + "."*90 + "\n")

    f_report.write("\n\n")

    bib_df = df_sec[df_sec['Seccion'] == "Referencias"]
    if not bib_df.empty:
        plt.figure()
        sns.barplot(data=bib_df, x="Revista", y="S_Rel_Size", hue="Era")
        plt.title("Peso Relativo de la Bibliografía respecto al total del Paper (%)")
        plt.savefig(f"{output_dir}/Analisis_Secciones/Densidad_Bibliografica.png")
        f_report.write("--- ANÁLISIS DE DENSIDAD BIBLIOGRÁFICA ---\n")
        bib_summary = bib_df.groupby(['Revista', 'Era'])['S_Rel_Size'].mean().unstack()
        f_report.write("Peso relativo medio de Referencias (% del total del paper):\n")
        f_report.write(bib_summary.to_string())
        f_report.write("\n\n")
        plt.close()

    plt.figure()
    sns.scatterplot(data=df, x="TTR", y="Std_Sent", hue="Revista", style="Era", s=250, alpha=0.6, edgecolor="black")
    plt.title("El Bingo de la IA: Riqueza Léxica vs. Variedad Sintáctica")
    plt.xlabel("TTR (Más a la derecha = Más vocabulario)")
    plt.ylabel("Std Sent Len (Más arriba = Oraciones más variadas)")
    

    plt.savefig(f"{output_dir}/Correlaciones_Bingo/Bingo_Global.png")
    f_report.write("LISTADO DE COORDENADAS (POSICIÓN EXACTA EN EL BINGO):\n")
    f_report.write("Este listado identifica cada punto del gráfico por su ID de archivo:\n")
    # Extraemos las coordenadas X (TTR) e Y (Std_Sent) de cada punto
    bingo_coords = df[["ID", "Era", "TTR", "Std_Sent", "IA_Score"]].sort_values("IA_Score", ascending=False)
    f_report.write(bingo_coords.to_string(index=False))
    f_report.write("\n\n")
    f_report.write("--- CORRELACIONES DEL BINGO (RIQUEZA VS SINTAXIS) ---\n")
    f_report.write(df[['TTR', 'Std_Sent', 'IA_Score']].corr().to_string())
    f_report.write("\n\n")
    f_report.write("LISTADO DE COORDENADAS (POSICIÓN EN EL BINGO):\n")
    bingo_coords = df[["ID", "Era", "TTR", "Std_Sent", "IA_Score"]].sort_values("IA_Score", ascending=False)
    f_report.write(bingo_coords.to_string(index=False))
    f_report.write("\n\n")
    plt.close()
    plt.figure(figsize=(10, 8))

    # Usamos 'size' para representar el IA_Score y un degradado de color (palette)
    scatter = sns.scatterplot(
        data=df, 
        x="TTR", 
        y="Std_Sent", 
        hue="Revista",      
        size="IA_Score",     
        style="Era",         
        sizes=(5, 400),     
        palette="tab10",  
        alpha=0.8, 
        edgecolor="black"
    )

    plt.title("Riqueza, Sintaxis y Probabilidad de Automatización")
    plt.xlabel("Riqueza Léxica (TTR)")
    plt.ylabel("Variedad Sintáctica (Std Sent Len)")
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left',labelspacing=1.2) # Mueve la leyenda afuera
    plt.grid(True, linestyle='--', alpha=0.5)

    plt.savefig(f"{output_dir}/Correlaciones_Bingo/Bingo_3D_Proyectado.png", bbox_inches='tight')
    plt.close()
    # --- INVASIÓN DE IA (Densidad de Marcadores) ---
    plt.figure()
    sns.lineplot(data=df, x="Fecha", y="IA_Score", hue="Revista", marker="D", linewidth=3)
    plt.axvline(pd.Timestamp('2022-11-30'), color='red', ls='--')
    plt.title("Índice de Sospecha: Densidad de Marcadores Lógicos IA (x1000 palabras)")
    plt.savefig(f"{output_dir}/Evolucion_Temporal/IA_Invasion_Index.png")
    f_report.write("6. ANÁLISIS DE LA HUELLA DIGITAL IA (IA_SCORE)\n")
    f_report.write("-" * 40 + "\n")
    f_report.write("Interpretación: El IA_Score mide la frecuencia de muletillas estructurales de LLMs por cada 1000 palabras.\n")

    ia_stats = df.groupby('Era')['IA_Score'].mean()
    if "Pre-IA" in ia_stats and "Post-IA" in ia_stats:
        diff_pct = ((ia_stats["Post-IA"] - ia_stats["Pre-IA"]) / ia_stats["Pre-IA"]) * 100
        f_report.write(f"Crecimiento global del Índice de Sospecha: {diff_pct:.2f}%\n")

    f_report.write(ia_stats.to_string())
    f_report.write("\n\n")
    plt.close()

    # --- BLOQUE NUEVO: AUDITORÍA DE INDICADORES IA (ORACIONES Y PORCENTAJES) ---
    f_report.write("\n" + "="*90 + "\n")
    f_report.write("7. AUDITORÍA DETALLADA DE INDICADORES DE ESCRITURA IA\n")
    f_report.write("="*90 + "\n")
    f_report.write("Este desglose analiza qué marcadores específicos del diccionario IA están apareciendo,\n")
    f_report.write("en qué frecuencia y cómo evolucionan entre eras.\n\n")

    marker_usage = []

    # Recorremos cada documento para extraer qué marcadores específicos usó
    for entry in data:
        with open(os.path.join("cleaned_jsons", entry['filename']), 'r', encoding='utf-8') as f_raw:
            raw_content = normalize_text(json.load(f_raw).get('content', ''))
        
        era = "Post-IA" if entry['era'] == "POST" else "Pre-IA"
        
        for category, markers in IA_MARKERS_DB.items():
            for m in markers:
                clean_m = normalize_text(m)
                count = raw_content.count(clean_m)
                if count > 0:
                    marker_usage.append({
                        "Era": era,
                        "Categoria": category,
                        "Indicador": m,
                        "Frecuencia": count,
                        "Archivo": entry['filename']
                    })

    if marker_usage:
        df_markers = pd.DataFrame(marker_usage)
        
        # 7.1. TOP INDICADORES POR ERA 
        f_report.write("7.1. TOP 15 INDICADORES MÁS USADOS POR ERA\n")
        f_report.write("-" * 50 + "\n")
        
        for era in ["Pre-IA", "Post-IA"]:
            f_report.write(f"\nERA: {era}\n")
            top_era = df_markers[df_markers['Era'] == era].groupby('Indicador')['Frecuencia'].sum().nlargest(15)
            # Calculamos el porcentaje de uso relativo en esta era
            total_era = top_era.sum()
            summary = pd.DataFrame({
                'Frec_Absoluta': top_era,
                '%_Uso_Relativo': (top_era / total_era * 100).round(2)
            })
            f_report.write(summary.to_string())
            f_report.write("\n")

        f_report.write("\n7.2. EVOLUCIÓN DE CATEGORÍAS DE INDICADORES\n")
        f_report.write("-" * 50 + "\n")
        cat_evo = df_markers.groupby(['Era', 'Categoria'])['Frecuencia'].sum().unstack()
        f_report.write(cat_evo.to_string())
        f_report.write("\n\n")

        f_report.write("7.3. DOCUMENTOS CON MAYOR USO DE 'ADJETIVACIÓN VACÍA' (Sospecha Alta)\n")
        adj_vacia = df_markers[df_markers['Categoria'] == "Adjetivacion_Vacia"].groupby(['Archivo', 'Era'])['Frecuencia'].sum().nlargest(10)
        f_report.write(adj_vacia.to_string())
        f_report.write("\n")
    
    # --- COMPARATIVA DE CAMPANAS DE GAUSS (ERA PRE VS POST) ---
    dist_metrics = ["TTR", "IA_Score", "Std_Sent"]
    for dm in dist_metrics:
        for rev in df['Revista'].unique():
            plt.figure(figsize=(12, 7))
            rev_data = df[df['Revista'] == rev]
            
            # Colores para distinguir eras
            colors = {"Pre-IA": "blue", "Post-IA": "red"}
            
            for era in rev_data['Era'].unique():
                data_era = rev_data[rev_data['Era'] == era][dm].dropna()
                if len(data_era) < 2: continue # Necesitamos al menos 2 puntos para una curva
                
                # 1. Dibujar el histograma suave (KDE)
                sns.kdeplot(data_era, fill=True, color=colors.get(era, "grey"), 
                            label=f"Densidad Real {era}", alpha=0.3)
                
                # 2. Calcular y dibujar la Curva de Bell Teórica (Normal)
                mu, std = norm.fit(data_era)
                xmin, xmax = plt.xlim()
                x = np.linspace(xmin, xmax, 100)
                p = norm.pdf(x, mu, std)
                plt.plot(x, p, color=colors.get(era, "grey"), linestyle="--", 
                         linewidth=2, label=f"Bell Teórica {era} (μ={mu:.2f})")
                f_report.write(f"DISTRIBUCIÓN GAUSSIANA | Revista: {rev} | Métrica: {dm} | Era: {era}\n")
                f_report.write(f"  > Media (mu): {mu:.4f} | Desv. Est (std): {std:.4f}\n")      
            
            plt.title(f"Desplazamiento de la Campana de Gauss: {dm}\nRevista: {rev}", fontsize=16)
            plt.xlabel(f"Valor de la métrica {dm}")
            plt.ylabel("Probabilidad / Densidad")
            plt.legend()
            plt.savefig(f"{output_dir}/Distribucion_Gral/Bell_Comparison_{rev}_{dm}.png")
            plt.close()


    metric = "IA_Score"
    magazines = df['Revista'].unique()

    colors = plt.cm.get_cmap('Set1', len(magazines))
    mag_colors = {mag: colors(i) for i, mag in enumerate(magazines)}

    plt.figure(figsize=(12, 7))

    for mag in magazines:
        mag_data = df[df['Revista'] == mag]
        current_color = mag_colors[mag]
        
        for era in ["Pre-IA", "Post-IA"]:
            data_era = mag_data[mag_data['Era'] == era][metric].dropna()
            
            if len(data_era) < 2:
                continue
                
            style = "-" if era == "Pre-IA" else "--"
            label_name = f"{mag} ({era})"
            
            mu, std = norm.fit(data_era)
            xmin, xmax = df[metric].min(), df[metric].max()
            x = np.linspace(xmin, xmax, 100)
            p = norm.pdf(x, mu, std)
            
            plt.plot(x, p, 
                     color=current_color, 
                     linestyle=style, 
                     linewidth=2.5, 
                     label=label_name)
            
            # Sombreado muy ligero para distinguir masas
            plt.fill_between(x, p, color=current_color, alpha=0.05)


    plt.title(f"Distribución de {metric}: Comparativa por Revista y Era", fontsize=15)
    plt.xlabel("Puntuación IA")
    plt.ylabel("Densidad")

    # Leyenda con colores por revista y estilos por era
    plt.legend(title="Revista (Color) | Era (Estilo)", bbox_to_anchor=(1.05, 1), loc='upper left')

    plt.grid(alpha=0.2)
    plt.tight_layout()
    plt.show()
    # --- MIMETIZACIÓN DE SECCIONES (KDE Curves) ---
    important_secs = ["Introduccion", "Conclusion", "Metodos", "Contenido"]
    colors = sns.color_palette("husl", len(important_secs)) 

    for m in ["S_TTR", "S_Std", ]:
        plt.figure(figsize=(14, 8))
        
        for i, sec in enumerate(important_secs):
            if sec in df_sec['Seccion'].unique():
                current_color = colors[i]  # Asignamos el mismo color a la sección para ambas eras
                
                subset_pre = df_sec[(df_sec['Seccion'] == sec) & (df_sec['Era'].str.contains("Pre"))]
                if not subset_pre.empty:
                    sns.kdeplot(subset_pre[m], 
                                label=f"Pre-IA: {sec}", 
                                color=current_color,
                                ls="-", 
                                linewidth=2,
                                alpha=0.6, # Un poco más suave para que el Post resalte
                                fill=False) # Relleno suave para ver la "masa" original

                subset_post = df_sec[(df_sec['Seccion'] == sec) & (df_sec['Era'].str.contains("Post"))]
                if not subset_post.empty:
                    sns.kdeplot(subset_post[m], 
                                label=f"Post-IA: {sec}", 
                                color=current_color,
                                ls="--", 
                                linewidth=3, # Más gruesa para notar el cambio
                                alpha=1)

        plt.title(f"Mimetización de Secciones: Distribución de {m} (Pre vs Post)\nLínea Sólida = Humano Tradicional | Línea Punteada = Era IA", fontsize=16)
        plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        plt.tight_layout()
        plt.savefig(f"{output_dir}/Distribucion_Gral/Secciones_KDE_Comparison_{m}.png")
        f_report.write(f"--- ESTADÍSTICAS DE MIMETIZACIÓN POR SECCIÓN ({m}) ---\n")
        stats_mimic = df_sec.groupby(['Seccion', 'Era'])[m].agg(['mean', 'std', 'skew']).reset_index()
        f_report.write(stats_mimic.to_string(index=False))
        f_report.write("\n\n")
        f_report.write(f"--- ANÁLISIS SINTÁCTICO DE SECCIONES ({m}) ---\n")
        # Agrupamos por sección y era para comparar cómo cambia la distribución
        stats_mimic = df_sec.groupby(['Seccion', 'Era'])[m].agg(['mean', 'std', 'skew']).reset_index()
        f_report.write("Cambio en la forma de la distribución (Mimetización):\n")
        f_report.write(stats_mimic.to_string(index=False))
        f_report.write("\n\n")
        plt.close()

    f_report.write("\n\n--- FIN DEL REPORTE ---\n")
    f_report.close()
    print(f"Reporte técnico sincronizado generado en: {report_path}")
    print(f"--- PROCESO TERMINADO ---")
    print(f"Revisa la carpeta '{output_dir}' para los 60+ gráficos.")


if __name__ == "__main__":
    generate_hyper_analysis("DATA.json")