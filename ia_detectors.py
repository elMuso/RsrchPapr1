import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


data = [
    {"Revista": "Busqueda 58", "Articulo": "#2", "ZeroGPT": 60.9, "Copyleaks": 100, "Grammarly": 86, "Quillbot": 92},
    {"Revista": "Busqueda 58", "Articulo": "#6", "ZeroGPT": 79.1, "Copyleaks": 100, "Grammarly": 45, "Quillbot": 99},
    {"Revista": "Busqueda 49", "Articulo": "#3", "ZeroGPT": 38.7, "Copyleaks": 0, "Grammarly": 0, "Quillbot": 0},
    {"Revista": "Busqueda 49", "Articulo": "#6", "ZeroGPT": 78.2, "Copyleaks": 0, "Grammarly": 0, "Quillbot": 0},
    {"Revista": "Punto Cero 35", "Articulo": "#1", "ZeroGPT": 21.8, "Copyleaks": 0, "Grammarly": 0, "Quillbot": 0},
    {"Revista": "Punto Cero 35", "Articulo": "#3", "ZeroGPT": 0.0, "Copyleaks": 0, "Grammarly": 0, "Quillbot": 0},
    {"Revista": "Punto Cero 40", "Articulo": "#2", "ZeroGPT": 12.9, "Copyleaks": 0, "Grammarly": 8, "Quillbot": 0},
    {"Revista": "Punto Cero 40", "Articulo": "#4", "ZeroGPT": 90.0, "Copyleaks": 0, "Grammarly": 0, "Quillbot": 0},
    {"Revista": "Punto Cero 51", "Articulo": "#1", "ZeroGPT": 21.0, "Copyleaks": 0, "Grammarly": 16, "Quillbot": 0},
    {"Revista": "Punto Cero 51", "Articulo": "#5", "ZeroGPT": 67.9, "Copyleaks": 0, "Grammarly": 6, "Quillbot": 0},
    {"Revista": "Orbis Tertius 1", "Articulo": "#3", "ZeroGPT": 41.0, "Copyleaks": 0, "Grammarly": 0, "Quillbot": 0},
    {"Revista": "Orbis Tertius 1", "Articulo": "#6", "ZeroGPT": 14.3, "Copyleaks": 0, "Grammarly": 0, "Quillbot": 0},
    {"Revista": "Orbis Tertius 18", "Articulo": "#6", "ZeroGPT": 73.8, "Copyleaks": 100, "Grammarly": 76, "Quillbot": 93},
    {"Revista": "Orbis Tertius 18", "Articulo": "#10", "ZeroGPT": 96.3, "Copyleaks": 100, "Grammarly": 71, "Quillbot": 49},
    {"Revista": "Orbis Tertius 7", "Articulo": "#2", "ZeroGPT": 29.2, "Copyleaks": 0, "Grammarly": 0, "Quillbot": 0},
    {"Revista": "Punto Cero 41", "Articulo": "#1", "ZeroGPT": 0.0, "Copyleaks": 100, "Grammarly": 0, "Quillbot": 0},
]

df = pd.DataFrame(data)
df["Identificador"] = df["Revista"] + " Art" + df["Articulo"]


plt.figure(figsize=(12, 7))
sns.set_style("whitegrid")


df_melted = df.melt(id_vars="Identificador", value_vars=["ZeroGPT", "Copyleaks", "Grammarly", "Quillbot"], 
                    var_name="Herramienta", value_name="Porcentaje")


ax = sns.barplot(data=df_melted, x="Identificador", y="Porcentaje", hue="Herramienta")


plt.xticks(rotation=45, ha='right')
plt.title("Auditoría de IA y Plagio por Artículo", fontsize=15)
plt.ylabel("Porcentaje (%)")
plt.xlabel("Revista y Número de Artículo")
plt.ylim(0, 110)
plt.legend(title="Herramientas", bbox_to_anchor=(1.05, 1), loc='upper left')

plt.tight_layout()
plt.show()