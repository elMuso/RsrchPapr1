import json
import os
import random
import pandas as pd

def extract_bibliography_corpus(master_json_path, cleaned_jsons_dir, output_file="AUDITORIA_BIBLIO_POST_IA.txt"):
    if not os.path.exists(master_json_path):
        print(f"Error: No se encuentra el archivo maestro {master_json_path}")
        return

    # 1. Identificar archivos de la era POST
    with open(master_json_path, "r", encoding="utf-8") as f:
        master_data = json.load(f)
    
    post_ia_files = [entry['filename'] for entry in master_data if entry['era'] == "POST"]
    print(f"Buscando en {len(post_ia_files)} archivos de la era Post-IA...")

    corpus_total = []

    # 2. Extraer secciones de Referencias
    for filename in post_ia_files:
        file_path = os.path.join(cleaned_jsons_dir, filename)
        if not os.path.exists(file_path):
            continue

        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            content = data.get("content", "").split("\n")
            elevations = data.get("elevations", [])

        # Identificar los límites de la sección "Referencias"
        ref_start_line = None
        next_section_line = None

        for i, elev in enumerate(elevations):
            if elev["category"] == "Referencias":
                ref_start_line = elev["line"] - 1 # Ajuste de índice base 0
                # El final es la siguiente elevación o el final del archivo
                if i + 1 < len(elevations):
                    next_section_line = elevations[i+1]["line"] - 1
                break
        
        if ref_start_line is not None:
            # Extraer las líneas de esa sección
            bib_lines = content[ref_start_line:next_section_line] if next_section_line else content[ref_start_line:]
            
            # Limpiar líneas vacías o muy cortas (ruido)
            clean_bib = [line.strip() for line in bib_lines if len(line.strip()) > 10]
            
            for line in clean_bib:
                corpus_total.append({
                    "archivo": filename,
                    "texto": line
                })

    if not corpus_total:
        print("No se encontraron líneas en la sección 'Referencias'.")
        return

    # 3. Selección aleatoria de 100 líneas
    sample_size = min(100, len(corpus_total))
    random_sample = random.sample(corpus_total, sample_size)

    # 4. Generar reporte de verificación manual
    with open(output_file, "w", encoding="utf-8") as f_out:
        f_out.write("="*80 + "\n")
        f_out.write(f"CORPUS DE VERIFICACIÓN MANUAL: BIBLIOGRAFÍA POST-IA (n={sample_size})\n")
        f_out.write("="*80 + "\n\n")
        
        for i, item in enumerate(random_sample, 1):
            f_out.write(f"[{i:03d}] ORIGEN: {item['archivo']}\n")
            f_out.write(f"      REF: {item['texto']}\n")
            f_out.write("-" * 40 + "\n")

    print(f"Proceso completado. Archivo generado: {output_file}")
    print(f"Total de líneas bibliográficas procesadas en el corpus: {len(corpus_total)}")

if __name__ == "__main__":
    # Ajusta estas rutas a tus nombres reales de archivos/carpetas
    EXTRACTOR_CONFIG = {
        "master_json": "DATA.json", # Tu JSON madre con la columna 'era'
        "jsons_folder": "cleaned_jsons"
    }
    
    extract_bibliography_corpus(
        EXTRACTOR_CONFIG["master_json"], 
        EXTRACTOR_CONFIG["jsons_folder"]
    )