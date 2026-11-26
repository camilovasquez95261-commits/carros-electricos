import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# ==============================================================================
# 1. CARGA Y EXPLORACIÓN INICIAL
# ==============================================================================
ruta = "Electric_Vehicle_Population_Data.csv"
df = pd.read_csv(ruta)

print("=" * 70)
print("1. INFORMACIÓN GENERAL DEL DATASET")
print("=" * 70)
print(df.info())
print("\nDimensiones iniciales (filas, columnas):", df.shape)
print("\nValores nulos iniciales:\n", df.isnull().sum())

# ==============================================================================
# 2. LIMPIEZA Y NORMALIZACIÓN DE DATOS
# ==============================================================================
# Estandarizar nombres de columnas (minúsculas y guiones bajos)
df.columns = (
    df.columns.str.strip()
    .str.lower()
    .str.replace(' ', '_')
    .str.replace('(', '', regex=False)
    .str.replace(')', '', regex=False)
    .str.replace('-', '_', regex=False)
)

# Eliminar filas o columnas completamente vacías y registros duplicados
df.dropna(axis=0, how="all", inplace=True)
df.dropna(axis=1, how="all", inplace=True)
df.drop_duplicates(inplace=True)

# Imputación de valores nulos en columnas de texto (str)
columnas_texto = ["county", "city", "vehicle_location", "electric_utility"]
for col in columnas_texto:
    df[col] = df[col].fillna("No registra")

# Imputación de valores nulos en columnas numéricas con la mediana
columnas_numericas = ["postal_code", "electric_range", "legislative_district", "2020_census_tract"]
for col in columnas_numericas:
    mediana = df[col].median()
    df[col] = df[col].fillna(mediana)

# Conversión a enteros exactos donde corresponde
df["postal_code"] = df["postal_code"].astype(int)
df["legislative_district"] = df["legislative_district"].astype(int)
df["2020_census_tract"] = df["2020_census_tract"].astype("Int64")

print("\n" + "=" * 70)
print("2. VERIFICACIÓN DESPUÉS DE LA LIMPIEZA")
print("=" * 70)
print("Nulos restantes:\n", df.isnull().sum())
print("\nEstadísticas descriptivas:\n", df.describe().round(1))

# ==============================================================================
# 3. FILTROS, CONSULTAS Y AGRUPACIONES
# ==============================================================================
print("\n" + "=" * 70)
print("3. CONSULTAS Y RESÚMENES")
print("=" * 70)

# Conteo por tipo de vehículo eléctrico (BEV vs PHEV)
print("\nCantidad por tipo de vehículo:\n", df["electric_vehicle_type"].value_counts())

# Top 10 marcas con más vehículos registrados
top_marcas = df["make"].value_counts().head(10)
print("\nTop 10 marcas:\n", top_marcas)

# Agrupación por marca: total de vehículos y autonomía eléctrica promedio
resumen_marcas = (
    df.groupby("make")
    .agg(
        total_vehiculos=("dol_vehicle_id", "count"),
        autonomia_promedio=("electric_range", "mean"),
        autonomia_maxima=("electric_range", "max"),
    )
    .sort_values(by="total_vehiculos", ascending=False)
    .reset_index()
)
resumen_marcas["autonomia_promedio"] = resumen_marcas["autonomia_promedio"].round(1)
print("\nResumen por marca (Top 10):\n", resumen_marcas.head(10))

# ==============================================================================
# 4. EXPORTACIÓN DE RESULTADOS (ARCHIVOS LIVIANOS PARA GITHUB)
# ==============================================================================
# Nota: No exportamos las 289,564 filas completas a Excel/CSV nuevo para no superar 25 MB en GitHub.
# Exportamos los reportes resumidos y una muestra limpia:
resumen_marcas.to_excel("resumen_marcas_ev.xlsx", index=False)
resumen_marcas.to_csv("resumen_marcas_ev.csv", index=False)

tesla_alta_autonomia = df[(df["make"] == "TESLA") & (df["electric_range"] >= 200)][
    ["make", "model", "model_year", "electric_range", "city", "county"]
]
tesla_alta_autonomia.head(5000).to_excel("muestra_tesla_200plus.xlsx", index=False)
print("\nArchivos exportados: resumen_marcas_ev.xlsx, resumen_marcas_ev.csv, muestra_tesla_200plus.xlsx")

# ==============================================================================
# 5. VISUALIZACIONES (GRÁFICAS)
# ==============================================================================
sns.set_style("whitegrid")

# Gráfica 1: Histograma de Año del Modelo (Model Year)
plt.figure(figsize=(9, 5))
sns.histplot(df["model_year"], bins=20, kde=True, color="#62109F", alpha=0.7)
plt.title("Distribución por Año del Modelo", fontsize=14, weight="bold")
plt.xlabel("Año del Modelo")
plt.ylabel("Cantidad de Vehículos")
plt.tight_layout()
plt.show()

# Gráfica 2: Boxplot de Autonomía Eléctrica (filtrando > 0 para ver rango real)
df_con_rango = df[df["electric_range"] > 0]
plt.figure(figsize=(7, 5))
sns.boxplot(y=df_con_rango["electric_range"], color="#62109F")
plt.title("Boxplot de Autonomía Eléctrica (Vehículos con Rango > 0)", fontsize=13, weight="bold")
plt.ylabel("Autonomía Eléctrica (Millas)")
plt.tight_layout()
plt.show()

# Gráfica 3: Barras del Top 10 Marcas
etiquetas = top_marcas.index.tolist()
valores = top_marcas.values.tolist()

plt.figure(figsize=(11, 5))
barras = plt.bar(
    etiquetas,
    valores,
    width=0.6,
    color="#132440",
    edgecolor="#16476A",
    linewidth=1.5,
    alpha=0.85,
    zorder=3,
)

for barra in barras:
    altura = barra.get_height()
    plt.text(
        barra.get_x() + barra.get_width() / 2.0,
        altura + 1500,
        f"{int(altura):,}",
        ha="center",
        va="bottom",
        fontsize=9,
        weight="bold",
    )

plt.title("Top 10 Marcas de Vehículos Eléctricos", fontsize=14, weight="bold", pad=15)
plt.xlabel("Marca", fontsize=11)
plt.ylabel("Cantidad de Vehículos", fontsize=11)
plt.xticks(rotation=30, ha="right")
plt.ylim(0, max(valores) * 1.12)
plt.grid(True, axis="y", linestyle="--", alpha=0.7, zorder=0)
plt.gca().set_facecolor("#f5f5f5")
plt.gca().spines["top"].set_visible(False)
plt.gca().spines["right"].set_visible(False)
plt.tight_layout()
plt.show()

# Gráfica 4: Dispersión Año del Modelo vs Autonomía Eléctrica (muestra de 5,000 registros)
muestra_disp = df_con_rango.sample(n=min(5000, len(df_con_rango)), random_state=42)
plt.figure(figsize=(9, 5))
plt.scatter(muestra_disp["model_year"], muestra_disp["electric_range"], color="#132440", alpha=0.4, marker="d")
plt.title("Gráfico de Dispersión: Año del Modelo vs Autonomía Eléctrica", fontsize=13, weight="bold")
plt.xlabel("Año del Modelo")
plt.ylabel("Autonomía Eléctrica (Millas)")
plt.grid(True, axis="y", linestyle="--", alpha=0.7, zorder=0)
plt.gca().set_facecolor("#f5f5f5")
plt.tight_layout()
plt.show()