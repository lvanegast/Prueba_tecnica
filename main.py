import pandas as pd
import json

from api_client import get_exchange_rate


def load_data():
    """Carga los 3 archivos de entrada y normaliza columnas."""
    inventario = pd.read_excel("data/inventario_base.xlsx")

    with open("data/costos_proveedor.json", "r") as f:
        costos = pd.DataFrame(json.load(f))
    costos.rename(columns={"sku_id": "SKU"}, inplace=True)

    competencia = pd.read_csv("data/competencia_mercado.csv")

    return inventario, costos, competencia


def merge_data(inventario, costos, competencia):
    """Combina los 3 DataFrames en uno solo."""
    return inventario.merge(costos, on="SKU", how="left").merge(competencia, on="SKU", how="left")


def filtrar_invalidos(df):
    """Detecta productos con datos inválidos o duplicados, los loguea y los excluye."""
    costo_invalido = df["costo_usd"].isna() | (df["costo_usd"] <= 0)
    stock_invalido = df["Stock"].isna() | (df["Stock"] <= 0)
    duplicados = df.duplicated(subset=["SKU"], keep="last")
    invalidos_mask = costo_invalido | stock_invalido | duplicados

    with open("output/error_log.txt", "w") as log:
        log.write("Productos excluidos:\n")
        for _, row in df[costo_invalido].iterrows():
            log.write(f"- {row['SKU']}: costo inválido (costo_usd={row['costo_usd']})\n")
            print(f"ADVERTENCIA: {row['SKU']} excluido (costo inválido)")
        for _, row in df[stock_invalido].iterrows():
            log.write(f"- {row['SKU']}: stock inválido (Stock={row['Stock']})\n")
            print(f"ADVERTENCIA: {row['SKU']} excluido (stock inválido)")
        for _, row in df[duplicados].iterrows():
            log.write(f"- {row['SKU']}: SKU duplicado\n")
            print(f"ADVERTENCIA: {row['SKU']} excluido (SKU duplicado)")

    if invalidos_mask.any():
        print("Log de errores guardado en output/error_log.txt")

    return df[~invalidos_mask]


def calcular_precios(df, tipo_cambio):
    """Aplica la lógica de negocio: costo local, margen dinámico, precio sugerido y competitividad."""
    df["Total_Costo_Local"] = (df["costo_usd"] + df["envio_usd"]) * tipo_cambio
    df["Margen"] = df["Stock"].apply(lambda s: 0.30 if s < 10 else 0.20)
    df["Precio_Sugerido"] = df["Total_Costo_Local"] * (1 + df["Margen"])
    df["Es_Competitivo"] = df["Precio_Sugerido"] < df["Precio_Competencia_Local"]
    return df


def generar_reporte(df):
    """Exporta el Excel y muestra el resumen en consola."""
    df.to_excel("output/Resultado_Analisis.xlsx", index=False)
    print(f"\nArchivo exportado: output/Resultado_Analisis.xlsx")

    total = len(df)
    competitivos = df["Es_Competitivo"].sum()
    pct = (competitivos / total * 100) if total > 0 else 0

    print("\n" + "=" * 50)
    print("RESUMEN DEL ANALISIS")
    print("=" * 50)
    print(f"Productos procesados: {total}")
    print(f"Productos competitivos: {competitivos} ({pct:.1f}%)")
    print(f"Productos no competitivos: {total - competitivos}")
    print("=" * 50)


def main():
    print("=" * 50)
    print("PIPELINE DE ANALISIS DE PRECIOS")
    print("=" * 50)

    tipo_cambio = get_exchange_rate()
    inventario, costos, competencia = load_data()
    df = merge_data(inventario, costos, competencia)
    df = filtrar_invalidos(df)
    df = calcular_precios(df, tipo_cambio)
    generar_reporte(df)


if __name__ == "__main__":
    main()
