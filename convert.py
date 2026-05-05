import json
import os
import re

CATEGORY_MAP = {
    "Resumen": ["Resumen"],
    "Abstract": ["Abstract", "Summary", "Executive Summary"],
    "Introduccion": ["INTRODUCCIÓN", "INTRODUCCION"],
    "Caso": ["del caso"],
    "Discusion": ["Discusion","Discusión"],
    "Marco": ["Marco teorico", "Marco teórico"],
    "Metodos": ["Metodos", "Métodos","METODOLOGÍA", "metodo", "método"],
    "Objetivos": ["Objetivos\n","Objetivos \n","Objetivos  \n"],
    "Resultado": ["Resultado", "Research Results", "Gathered Info", "Findings", "Analysis"],
    "Conclusion": ["Conclusion", "Conclusiones", "Conclusión"],
    "Recomendacion":["Recomendaciones"],
    "Referencias": ["Referencias", "Bibliografia","Bibliografía"]
}

def clean_to_plain_text(text):
    lines = [line for line in text.split('\n') if '|' not in line]
    
    clean_lines = []
    for line in lines:
        line = re.sub(r'^#+\s+', '', line)
        line = re.sub(r'^(\s*)-\s+', r'\1', line)
        line = re.sub(r'[*_]{1,3}', '', line)
        line = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', line)
        if re.match(r'^-{3,}$', line.strip()):
            continue
        clean_lines.append(line.rstrip())
    
    return "\n".join(clean_lines)

def process_md_to_json(md_path, output_folder):
    base_name = os.path.basename(md_path).replace(".md", "")
    json_filename = os.path.join(output_folder, f"{base_name}.json")

    with open(md_path, "r", encoding="utf-8") as f:
        full_text = f.read()

    clean_text = clean_to_plain_text(full_text)
    final_lines = clean_text.split('\n')
    raw_lines = full_text.split('\n')
    
    elevations = []
    current_clean_idx = 0

    for raw_line in raw_lines:
        if '|' in raw_line:
            continue
        
        is_header = raw_line.strip().startswith('#')
        
        if is_header:
            header_level = len(re.match(r'^#+', raw_line.strip()).group())
            default_category = "Subtitulo_1" if header_level <= 2 else "Subtitulo_2"
            
            match_text = re.sub(r'^#+\s+', '', raw_line)
            
            found_match = False
            for canonical_name, aliases in CATEGORY_MAP.items():
                for alias in aliases:
                    # We match against the text that still has the trailing \n
                    if alias.lower() in match_text.lower():
                        elevations.append({
                            "line": current_clean_idx + 1,
                            "category": canonical_name
                        })
                        found_match = True
                        break
                if found_match: break
                
            if not found_match:
                elevations.append({
                    "line": current_clean_idx + 1,
                    "category": default_category
                })
        
        current_clean_idx += 1
        if current_clean_idx >= len(final_lines):
            break

    app_state = {
        "savefilename": base_name,
        "content": "\n".join(final_lines),
        "elevations": elevations
    }

    with open(json_filename, "w", encoding="utf-8") as f:
        json.dump(app_state, f, indent=2, ensure_ascii=False)
    
    print(f"Processed: {base_name} -> {len(elevations)} tags")

def main():
    input_dir = "input_mds"
    output_dir = "output_jsons"
    
    os.makedirs(input_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)
    
    md_files = [f for f in os.listdir(input_dir) if f.endswith(".md")]
    
    if not md_files:
        print("Put your .md files in 'input_mds' folder first.")
        return

    for md_file in md_files:
        process_md_to_json(os.path.join(input_dir, md_file), output_dir)

if __name__ == "__main__":
    main()