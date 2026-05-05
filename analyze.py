import json
import os
import spacy
import numpy as np
from collections import Counter
from datetime import datetime

# Cargamos el modelo en español.
nlp = spacy.load("es_core_news_lg")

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

def get_clean_text_stats(text, baseline_freqs=None, total_baseline_tokens=0, is_section=False):
    if not text.strip(): return None
    
    doc = nlp(text)
    all_tokens = [t.lemma_.lower() for t in doc if not t.is_punct and not t.is_space]
    total_tokens = len(all_tokens)
    if total_tokens == 0: return None

    # Métricas de complejidad (Comunes a ambos)
    sentences = [s for s in doc.sents if len(s.text.strip()) > 5]
    sent_lens = [len(s) for s in sentences]

    stats = {
        "word_count": total_tokens,
        "sent_count": len(sentences),
        "complexity": {
            "avg_sent_len": round(np.mean(sent_lens), 2) if sent_lens else 0,
            "std_sent_len": round(np.std(sent_lens), 2) if sent_lens else 0,
            "ttr": round(len(set(all_tokens)) / total_tokens, 4)
        }
    }

    # LÓGICA DE EXCLUSIÓN: Solo documento completo lleva análisis de términos
    if not is_section:
        freqs = Counter(all_tokens)
        
        # 1. Top Terms (Solo nivel documento)
        stats["top_terms"] = [
            {"word": word, "density": round((count / total_tokens) * 100, 3)}
            for word, count in freqs.most_common(15)
        ]

        # 2. Marcadores Emergentes (Solo nivel documento)
        emerging_markers = {}
        if baseline_freqs is not None and total_baseline_tokens > 0:
            for word, count in freqs.items():
                if len(word) < 2: continue
                current_share = count / total_tokens
                prev_share = baseline_freqs.get(word, 1) / total_baseline_tokens
                incremento = (current_share / prev_share)
                if current_share > 0.0005 and incremento > 1.3:
                    emerging_markers[word] = round((incremento - 1) * 100, 2)
        
        stats["emerging_markers"] = dict(sorted(emerging_markers.items(), key=lambda item: item[1], reverse=True)[:25])

    return stats

def process_research_suite(input_folder):
    master_results = []
    last_issue_memory = {} 

    existing_files = [f for f in RELEASES_METADATA.keys() if os.path.exists(os.path.join(input_folder, f))]
    sorted_files = sorted(existing_files, key=lambda x: datetime.fromisoformat(RELEASES_METADATA[x]['date']))

    for filename in sorted_files:
        meta = RELEASES_METADATA[filename]
        mag_name = meta['magazine']
        
        with open(os.path.join(input_folder, filename), 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        prev_data = last_issue_memory.get(mag_name, {"freqs": None, "total": 0})
        
        # 1. Documento Completo (CON top_terms)
        doc_stats = get_clean_text_stats(
            data['content'], 
            prev_data["freqs"], 
            prev_data["total"], 
            is_section=False
        )

       # 2. Secciones con lógica de "Contenido" para subtítulos huérfanos
        lines = data['content'].split('\n')
        elevations = data['elevations']
        
        sections_text_accumulator = {}
        
        # Definimos qué secciones NO aceptan subtítulos dentro de ellas
        CLOSED_SECTIONS = ["Resumen", "Abstract", "Introduccion", "Referencias", "Objetivos", "Titulo"]
        
        current_macro_section = "Contenido" # Iniciamos en Contenido por defecto

        for i, elev in enumerate(elevations):
            cat = elev['category']
            start = elev['line'] - 1
            end = elevations[i+1]['line'] - 1 if i+1 < len(elevations) else len(lines)
            segment_text = "\n".join(lines[start:end]).strip()

            # LÓGICA DE CLASIFICACIÓN
            if cat in ["Subtitulo_1", "Subtitulo_2"]:
                # Si venimos de una sección cerrada, el subtítulo resetea a "Contenido"
                if current_macro_section in CLOSED_SECTIONS:
                    current_macro_section = "Contenido"
                # Si current_macro_section ya es algo como "Marco", se queda ahí.
            else:
                # Es una categoría real (Introducción, Marco, etc.)
                current_macro_section = cat
            
            if current_macro_section not in sections_text_accumulator:
                sections_text_accumulator[current_macro_section] = ""
            
            sections_text_accumulator[current_macro_section] += "\n" + segment_text

        # Análisis final de los acumulados
        sections_analysis = {}
        for sec_name, full_text in sections_text_accumulator.items():
            stats = get_clean_text_stats(full_text, is_section=True)
            if stats:
                sections_analysis[sec_name] = stats

        master_results.append({
            "filename": filename,
            "metadata": meta,
            "year": datetime.fromisoformat(meta['date']).year,
            "era": "POST" if datetime.fromisoformat(meta['date']).year >= 2023 else "PRE",
            "document_stats": doc_stats,
            "sections": sections_analysis
        })

        # Actualizar memoria léxica
        current_tokens = [t.lemma_.lower() for t in nlp(data['content']) if not t.is_punct and not t.is_space]
        last_issue_memory[mag_name] = {
            "freqs": Counter(current_tokens),
            "total": len(current_tokens)
        }
        
        print(f"Procesado: {filename}.")

    return master_results

if __name__ == "__main__":
    FINAL_DATA = process_research_suite("cleaned_jsons") 
    with open("DATA.json", "w", encoding="utf-8") as f:
        json.dump(FINAL_DATA, f, indent=2, ensure_ascii=False)
    print("\n--- DATA.json GENERADO ---")