
RELEASES_METADATA = {
    "busq49.json": {"univ": "UMSS", "date": "2017-01-01", "magazine": "Busqueda"},
    "busq51.json": {"univ": "UMSS", "date": "2018-01-01", "magazine": "Busqueda"},
    "busq52.json": {"univ": "UMSS", "date": "2018-06-01", "magazine": "Busqueda"},
    "busq53.json": {"univ": "UMSS", "date": "2021-01-01", "magazine": "Busqueda"},
    "busq54.json": {"univ": "UMSS", "date": "2024-01-01", "magazine": "Busqueda"},
    "busq55.json": {"univ": "UMSS", "date": "2024-06-01", "magazine": "Busqueda"},
    "busq56.json": {"univ": "UMSS", "date": "2025-01-01", "magazine": "Busqueda"},
    "busq57.json": {"univ": "UMSS", "date": "2025-06-01", "magazine": "Busqueda"},
    "busq58.json": {"univ": "UMSS", "date": "2026-01-01", "magazine": "Busqueda"},

    "puntocero34.json": {"univ": "UCB", "date": "2017-01-01", "magazine": "Punto Cero"},
    "puntocero35.json": {"univ": "UCB", "date": "2017-06-01", "magazine": "Punto Cero"},
    "puntocero36.json": {"univ": "UCB", "date": "2018-01-01", "magazine": "Punto Cero"},
    "puntocero38.json": {"univ": "UCB", "date": "2019-01-01", "magazine": "Punto Cero"},
    "puntocero39.json": {"univ": "UCB", "date": "2019-06-01", "magazine": "Punto Cero"},
    "puntocero40.json": {"univ": "UCB", "date": "2020-01-01", "magazine": "Punto Cero"},
    "puntocero41.json": {"univ": "UCB", "date": "2020-06-01", "magazine": "Punto Cero"},
    "puntocero42.json": {"univ": "UCB", "date": "2021-01-01", "magazine": "Punto Cero"},
    "puntocero43.json": {"univ": "UCB", "date": "2021-06-01", "magazine": "Punto Cero"},
    "puntocero44.json": {"univ": "UCB", "date": "2022-01-01", "magazine": "Punto Cero"},
    "puntocero45.json": {"univ": "UCB", "date": "2022-06-01", "magazine": "Punto Cero"},
    "puntocero46.json": {"univ": "UCB", "date": "2023-01-01", "magazine": "Punto Cero"},
    "puntocero47.json": {"univ": "UCB", "date": "2023-06-01", "magazine": "Punto Cero"},
    "puntocero48.json": {"univ": "UCB", "date": "2024-01-01", "magazine": "Punto Cero"},
    "puntocero49.json": {"univ": "UCB", "date": "2024-06-01", "magazine": "Punto Cero"},
    "puntocero50.json": {"univ": "UCB", "date": "2025-01-01", "magazine": "Punto Cero"},
    "puntocero51.json": {"univ": "UCB", "date": "2025-06-01", "magazine": "Punto Cero"},

    "upal_1.json": {"univ": "UPAL", "date": "2017-01-01", "magazine": "Orbis Tertius"},
    "upal_2.json": {"univ": "UPAL", "date": "2017-06-01", "magazine": "Orbis Tertius"},
    "upal_3.json": {"univ": "UPAL", "date": "2018-01-01", "magazine": "Orbis Tertius"},
    "upal_4.json": {"univ": "UPAL", "date": "2018-06-01", "magazine": "Orbis Tertius"},
    "upal_5.json": {"univ": "UPAL", "date": "2019-01-01", "magazine": "Orbis Tertius"},
    "upal_6.json": {"univ": "UPAL", "date": "2019-06-01", "magazine": "Orbis Tertius"},
    "upal_7.json": {"univ": "UPAL", "date": "2020-01-01", "magazine": "Orbis Tertius"},
    "upal_8.json": {"univ": "UPAL", "date": "2020-06-01", "magazine": "Orbis Tertius"},
    "upal_9.json": {"univ": "UPAL", "date": "2021-01-01", "magazine": "Orbis Tertius"},
    "upal_10.json": {"univ": "UPAL", "date": "2021-06-01", "magazine": "Orbis Tertius"},
    "upal_11.json": {"univ": "UPAL", "date": "2022-01-01", "magazine": "Orbis Tertius"},
    "upal_12.json": {"univ": "UPAL", "date": "2022-06-01", "magazine": "Orbis Tertius"},
    "upal_13.json": {"univ": "UPAL", "date": "2023-01-01", "magazine": "Orbis Tertius"},
    "upal_14.json": {"univ": "UPAL", "date": "2023-06-01", "magazine": "Orbis Tertius"},
    "upal_15.json": {"univ": "UPAL", "date": "2024-01-01", "magazine": "Orbis Tertius"},
    "upal_16.json": {"univ": "UPAL", "date": "2024-06-01", "magazine": "Orbis Tertius"},
    "upal_17.json": {"univ": "UPAL", "date": "2025-01-01", "magazine": "Orbis Tertius"},
    "upal_18.json": {"univ": "UPAL", "date": "2025-06-01", "magazine": "Orbis Tertius"},   
}

import json
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
from datetime import datetime
from scipy.stats import linregress

# --- CONFIGURACIÓN ---
BLACKLIST = [

]

CACHE_DIR = "lexical_cache"
INPUT_DIR = "cleaned_jsons"
OUTPUT_DIR = "trends_output"
os.makedirs(CACHE_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# (Mantenemos RELEASES_METADATA igual que en tu snippet...)

def get_top_tokens_cached(filename, content):
    cache_path = os.path.join(CACHE_DIR, filename)
    if os.path.exists(cache_path):
        with open(cache_path, "r", encoding="utf-8") as f:
            return json.load(f)
    
    import spacy
    nlp = spacy.load("es_core_news_lg")
    doc = nlp(content)
    tokens = [t.lemma_.lower() for t in doc if not t.is_punct and not t.is_space and len(t.lemma_) > 2]
    
    freqs = dict(Counter(tokens).most_common(2000))
    total_tokens = len(tokens)
    
    cache_data = {"total": total_tokens, "freqs": freqs}
    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump(cache_data, f, ensure_ascii=False)
    return cache_data

def find_homogenized_terms_v2(df):
    results = []
    # Comparamos PRE-IA con el bloque consolidado 2025-2026
    df_pre = df[df['Era_Gen'] == "PRE"]
    df_post = df[df['Era'] == "C"]
    
    common_words = set(df_pre['Palabra']).intersection(set(df_post['Palabra']))

    for word in common_words:
        s_pre = df_pre[df_pre['Palabra'] == word]['Densidad']
        s_post = df_post[df_post['Palabra'] == word]['Densidad']
        
        if len(s_pre) > 2 and len(s_post) > 2:
            cv_pre = s_pre.std() / s_pre.mean() if s_pre.mean() > 0 else 0
            cv_post = s_post.std() / s_post.mean() if s_post.mean() > 0 else 0
            
            # Si la variabilidad cayó a menos de la mitad
            if cv_pre > (cv_post * 2) and s_post.mean() > 0.03:
                results.append({
                    "Palabra": word,
                    "Estabilizacion": (cv_pre - cv_post) / cv_pre * 100,
                    "Densidad_Media": s_post.mean(),
                    "Variabilidad_Post": cv_post
                })
    return pd.DataFrame(results).sort_values(by="Estabilizacion", ascending=False)

def find_homogenized_consenso_v3(df):
    """
    Detecta palabras que:
    1. Están presentes en las 3 revistas durante la era de Consolidación.
    2. Su variabilidad (CV) ha caído drásticamente.
    3. Comparten la misma dirección de tendencia (Slope) en todas las revistas.
    """
    results = []
    revistas_unicas = df['Revista'].unique()
    
    # Bloques de datos por Era
    df_pre = df[df['Era_Gen'] == "PRE"]
    df_post = df[df['Era'] == "C"]
    
    # Intersección: Palabras que están en las 3 revistas en la era consolidada
    words_in_all_revs = set(df_post[df_post['Revista'] == revistas_unicas[0]]['Palabra'])
    for rev in revistas_unicas[1:]:
        words_in_all_revs &= set(df_post[df_post['Revista'] == rev]['Palabra'])

    for word in words_in_all_revs:
        # 1. Análisis de Estabilización (Varianza)
        s_pre = df_pre[df_pre['Palabra'] == word]['Densidad']
        s_post = df_post[df_post['Palabra'] == word]['Densidad']
        
        if len(s_pre) > 2 and len(s_post) > 2:
            cv_pre = s_pre.std() / s_pre.mean() if s_pre.mean() > 0 else 0
            cv_post = s_post.std() / s_post.mean() if s_post.mean() > 0 else 0
            
            # 2. Análisis de Dirección (Ángulo/Slope) por revista
            slopes = []
            for rev in revistas_unicas:
                sub_rev = df_post[(df_post['Palabra'] == word) & (df_post['Revista'] == rev)]
                if len(sub_rev) >= 2:
                    x = (sub_rev['Fecha'] - sub_rev['Fecha'].min()).dt.days
                    slope, _, _, _, _ = linregress(x, sub_rev['Densidad'])
                    slopes.append(slope)
            
            # CRITERIO DE CONSENSO:
            # - CV cayó a menos de la mitad (Aplanamiento)
            # - Todos los Slopes tienen el mismo signo (Misma dirección)
            if cv_pre > (cv_post * 2) and len(slopes) == len(revistas_unicas):
                mismo_sentido = all(s > 0 for s in slopes) or all(s < 0 for s in slopes)
                
                if mismo_sentido and s_post.mean() > 0.02:
                    results.append({
                        "Palabra": word,
                        "Estabilizacion": (cv_pre - cv_post) / cv_pre * 100,
                        "Densidad_Media": s_post.mean(),
                        "Direccion": "ASC" if slopes[0] > 0 else "DESC"
                    })
                    
    return pd.DataFrame(results).sort_values(by="Estabilizacion", ascending=False)

# --- Actualización en run_trend_search() ---
# Sustituir la llamada a find_homogenized_terms_v2 por:
# df_homo = find_homogenized_consenso_v3(df)

def run_trend_search():
    density_evolution_data = []
    
    # 1. Procesamiento de archivos
    sorted_files = sorted(RELEASES_METADATA.keys(), 
                         key=lambda x: datetime.fromisoformat(RELEASES_METADATA[x]['date']))

    for filename in sorted_files:
        path = os.path.join(INPUT_DIR, filename)
        if not os.path.exists(path): continue
        
        with open(path, "r", encoding="utf-8") as f:
            raw_data = json.load(f)
        
        lex_data = get_top_tokens_cached(filename, raw_data['content'])
        meta = RELEASES_METADATA[filename]
        date_ts = pd.to_datetime(meta['date'])
        
        # Clasificación por Etapas Críticas[cite: 1]
        if date_ts < pd.Timestamp('2023-01-01'):
            era_label = "A"
        elif date_ts < pd.Timestamp('2025-01-01'):
            era_label = "B"
        else:
            era_label = "C"
            
        for word, count in lex_data['freqs'].items():
            if word not in BLACKLIST and len(word) > 2:
                density_evolution_data.append({
                    "Fecha": date_ts,
                    "Revista": meta['magazine'],
                    "Palabra": word,
                    "Densidad": (count / lex_data['total']) * 100,
                    "Era": era_label,
                    "Era_Gen": "POST" if date_ts >= pd.Timestamp('2023-01-01') else "PRE"
                })

    df = pd.DataFrame(density_evolution_data)

    # 2. DETECCIÓN DE TENDENCIAS EMERGENTES (Enfoque 2024-2026)
    print("Analizando picos de tendencia en el bloque de consolidación...")
    recent_trends = []
    df_recent = df[df['Fecha'] >= pd.Timestamp('2024-01-01')]
    
    for word in df_recent['Palabra'].unique():
        sub = df_recent[df_recent['Palabra'] == word]
        
        # FIX: Solo calcular si hay más de una fecha única
        if sub['Fecha'].nunique() >= 2:
            x = (sub['Fecha'] - sub['Fecha'].min()).dt.days
            y = sub['Densidad']
            slope, _, _, _, _ = linregress(x, y)
            if slope > 0.0001:
                recent_trends.append({"palabra": word, "slope": slope, "count": len(sub['Revista'].unique())})

    top_recent = sorted(recent_trends, key=lambda x: x['slope'], reverse=True)[:20]

   # 3. GENERACIÓN DE AUDITORIA_ESTADISTICA.txt
    df_homo = find_homogenized_consenso_v3(df)
    report_path = f"{OUTPUT_DIR}/AUDITORIA_ESTADISTICA.txt"
    # --- GRÁFICO DE CONVERGENCIA ESTRUCTURAL ---
    if not df_homo.empty:
        top_words_plot = df_homo.head(8)['Palabra'].tolist()  # Reducimos a 8 para claridad
        

        
        # --- GRÁFICO DE CONVERGENCIA ESTRUCTURAL (OPTIMIZADO) ---
        fig, axes = plt.subplots(2, 4, figsize=(16, 10), sharey=False)
        axes = axes.flatten()
        
        for i, word in enumerate(top_words_plot):
            word_data = df[df['Palabra'] == word]
            
            # 1. Dibujamos líneas
            # Quitamos el legend=True del loop para controlarlo manualmente
            sns.lineplot(ax=axes[i], data=word_data, x="Era", y="Densidad", 
                         hue="Revista", marker="o", legend=(i == 0), palette="viridis")
            
            axes[i].set_title(f"'{word}'", fontsize=11, fontweight='bold')
            axes[i].set_xlabel("")
            axes[i].set_ylabel("Densidad %" if i % 4 == 0 else "") # Solo etiqueta eje Y en la primera columna
            
            # 2. MOVER LEYENDA A TOP LEFT (Solo en el primer plot)
            if i == 0 and axes[0].get_legend():
                axes[0].legend(loc='upper left', fontsize='small', title="Revistas")

            # Resaltar el área de consolidación
            axes[i].axvspan("B", "C", color='gray', alpha=0.1)

        plt.suptitle("Convergencia de Estilo Inter-Revistas (2017-2026)", 
                     fontsize=18, fontweight='bold', y=0.98)
        
        # 3. REDUCIR ESPACIADO ENTRE PLOTS
        # hspace: espacio vertical, wspace: espacio horizontal
        plt.subplots_adjust(hspace=0.25, wspace=0.2, top=0.90, bottom=0.08, left=0.05, right=0.95)
        
        plt.savefig(f"{OUTPUT_DIR}/CONVERGENCIA_REAL_IA.png", dpi=300)
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("================================================================================\n")
        f.write("INFORME DE EVOLUCIÓN LÉXICA TRICRONOLÓGICO (2017-2026)\n")
        f.write("================================================================================\n\n")

        # PARTE 1: TENDENCIAS EMERGENTES (Igual que antes)
        f.write("PARTE 1: TENDENCIAS EMERGENTES (Pico 2024-2026)\n")
        f.write(f"{'Palabra':<20} | {'Pendiente':<12} | {'Revistas':<10}\n")
        f.write("-" * 50 + "\n")
        for t in top_recent:
            f.write(f"{t['palabra']:<20} | {t['slope']:<12.6f} | {t['count']:<10}\n")

        # PARTE 2: EVOLUCIÓN DE DENSIDAD POR ERAS (Las 3 columnas que pediste)
        f.write("\nPARTE 2: COMPARATIVA DE DENSIDAD POR ERAS (Aplanamiento Estructural)\n")
        header = f"{'Palabra':<20} | {'PRE-IA %':<12} | {'TRANS. %':<12} | {'CONS. %':<12} | {'ESTAB.%'}"
        f.write(header + "\n")
        f.write("-" * len(header) + "\n")
        
        if not df_homo.empty:
            for _, row in df_homo.head(45).iterrows():
                p = row['Palabra']
                # Calculamos medias por era para esta palabra específica
                m_pre = df[(df['Palabra'] == p) & (df['Era'].str.contains("1."))]['Densidad'].mean()
                m_tra = df[(df['Palabra'] == p) & (df['Era'].str.contains("2."))]['Densidad'].mean()
                m_con = df[(df['Palabra'] == p) & (df['Era'].str.contains("3."))]['Densidad'].mean()
                
                f.write(f"{p:<20} | {m_pre:<12.4f} | {m_tra:<12.4f} | {m_con:<12.4f} | {row['Estabilizacion']:.2f}%\n")
        else:
            f.write("Sin datos suficientes para la comparativa de eras.\n")

    print(f"Proceso completado. Informe detallado en: {report_path}")

if __name__ == "__main__":
    run_trend_search()


