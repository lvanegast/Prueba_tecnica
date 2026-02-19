# Pipeline de Analisis de Precios - Prueba Tecnica

## Descripcion

Pipeline de automatizacion que integra datos de inventario, costos de proveedor y precios de competencia con el tipo de cambio USD/COP en tiempo real para generar un analisis de precios competitivos.

## Requisitos

- Python 3.8+
- Conexion a internet (para consultar tipo de cambio)

## Instalacion

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
pip install -r requirements.txt
```

## Ejecucion

```bash
python main.py
```

## Estructura del proyecto

```
├── main.py                        # Pipeline principal
├── api_client.py                  # Consumo de API con reintentos
├── requirements.txt               # Dependencias
├── data/
│   ├── inventario_base.xlsx       # Datos de inventario
│   ├── costos_proveedor.json      # Costos del proveedor en USD
│   └── competencia_mercado.csv    # Precios de la competencia
├── output/
│   ├── Resultado_Analisis.xlsx    # Archivo de salida generado
│   └── error_log.txt              # Log de productos excluidos
└── docs/
    └── Prueba Técnica.pdf         # Enunciado original
```

## Archivos de entrada

| Archivo | Descripcion |
|---------|-------------|
| `data/inventario_base.xlsx` | Inventario con SKU, Stock y Ubicacion |
| `data/costos_proveedor.json` | Costos y envio en USD por SKU |
| `data/competencia_mercado.csv` | Precios de la competencia en moneda local |

## Archivos de salida

| Archivo | Descripcion |
|---------|-------------|
| `output/Resultado_Analisis.xlsx` | Analisis completo con precios sugeridos |
| `output/error_log.txt` | Productos excluidos por datos invalidos |

## Logica de negocio

- **Costo local**: `(costo_usd + envio_usd) * tipo_cambio`
- **Margen**: 30% si Stock < 10, 20% en caso contrario
- **Precio sugerido**: `Costo local * (1 + Margen)`
- **Competitividad**: el precio sugerido es menor al precio de la competencia

## Validacion de datos

Los productos son excluidos del reporte y registrados en `error_log.txt` si:
- `costo_usd` es nulo o menor/igual a 0
- `Stock` es nulo o menor/igual a 0
- El SKU esta duplicado en los datos de entrada

## Consumo de API

El modulo `api_client.py` consulta el tipo de cambio USD/COP con el siguiente flujo:

1. Intenta la API primaria (`open.er-api.com`) con 3 reintentos
2. Si falla, intenta una API secundaria de fallback con 3 reintentos
3. Si ambas fallan, el pipeline se detiene con un mensaje de error