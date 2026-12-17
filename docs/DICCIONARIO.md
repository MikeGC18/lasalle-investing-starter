# Diccionario de datos — LaSalle Investing RA1

## 1. Descripción general

El proyecto construye un Data Lake financiero con datos históricos diarios de tres instrumentos:

- Tesla (`TSLA`), cotizada en NASDAQ y expresada en USD.
- Xiaomi (`1810.HK`), cotizada en Hong Kong y expresada en HKD.
- Apple (`AAPL`), cotizada en NASDAQ y expresada en USD.

El histórico utilizado comprende desde el 1 de abril hasta el 22 de octubre de 2026.

El procesamiento se organiza en tres zonas: RAW, CLEAN y CURATED.

## 2. Zona RAW

**Ruta:** `lake/raw/yahoo/`

Contiene las respuestas originales descargadas de Yahoo Finance en formato JSON.

| Campo | Descripción |
|---|---|
| `ticker` | Símbolo bursátil del instrumento. |
| `timestamp` | Instante asociado a cada observación. |
| `close` | Precio de cierre diario. |

Cada descarga incluye un `manifest.json` con información de procedencia:

| Campo | Descripción |
|---|---|
| `ticker` | Instrumento descargado. |
| `file` | Nombre del archivo JSON. |
| `url` | Dirección de origen de la descarga. |
| `provider` | Proveedor de datos. |
| `downloaded_at` | Fecha y hora de descarga. |
| `sha256` | Huella digital del archivo para verificar su integridad. |
| `requested_start` | Fecha inicial solicitada. |
| `requested_end` | Fecha final solicitada. |

Los ficheros RAW se conservan sin modificar.

## 3. Zona CLEAN

**Ruta:** `lake/clean/prices/`

Contiene los precios procesados por PySpark y almacenados en formato Parquet.

| Columna | Tipo lógico | Descripción |
|---|---|---|
| `ticker` | Texto | Símbolo bursátil. |
| `date` | Fecha | Fecha de la sesión bursátil. |
| `close` | Numérico | Precio de cierre. |
| `year` | Entero | Año de la observación, utilizado para particionar. |
| `month` | Entero | Mes de la observación, utilizado para particionar. |

### Particionado

Los datos se organizan por año y mes:

`year=2026/month=4/`

Este diseño facilita la lectura de periodos concretos.

## 4. Zona CURATED

**Ruta:** `lake/curated/features/`

Contiene las características calculadas por el ETL para cada instrumento.

| Columna | Tipo lógico | Descripción |
|---|---|---|
| `ticker` | Texto | Símbolo bursátil. |
| `snapshot_date` | Fecha | Última fecha disponible del instrumento. |
| `observations` | Entero | Número de observaciones utilizadas. |
| `return_5` | Numérico | Variación del cierre respecto al de cinco sesiones anteriores. |
| `return_20` | Numérico | Variación del cierre respecto al de veinte sesiones anteriores. |
| `return_60` | Numérico | Variación del cierre respecto al de sesenta sesiones anteriores. |
| `volatility_20` | Numérico | Desviación típica poblacional de los rendimientos diarios de la ventana de veinte sesiones. |

Los datos se particionan por `snapshot_date`.

## 5. Informe de calidad

**Ruta:** `reports/quality.json`

Registra información sobre el procesamiento:

| Campo | Descripción |
|---|---|
| `engine` | Motor de procesamiento utilizado. |
| `generated_at` | Fecha y hora de generación del informe. |
| `read` | Número total de observaciones leídas, incluidos cierres nulos. |
| `rejected_null_close` | Número de observaciones descartadas por cierre nulo. |
| `clean` | Número de filas conservadas. |
| `companies` | Número de instrumentos procesados. |
| `snapshot_date` | Fecha del snapshot. |
| `source_manifest` | Manifiesto RAW utilizado. |
| `parquet_reread` | Número de filas recuperadas al releer Parquet. |

## 6. Selección de candidatos

**Ruta:** `reports/selection.json`

Contiene los resultados de la selección para los horizontes 1W, 1M y 3M.

| Campo | Descripción |
|---|---|
| `snapshot_date` | Fecha de referencia de la selección. |
| `universe` | Instrumentos incluidos en el universo. |
| `candidates` | Lista de candidatos evaluados. |
| `ticker` | Instrumento evaluado. |
| `horizon` | Horizonte temporal. |
| `score` | Puntuación calculada por la estrategia. |
| `generated_at` | Fecha y hora de generación. |
| `strategy_sha256` | Hash de la estrategia utilizada. |
| `features_sha256` | Hash de las características utilizadas. |

Se conservan los candidatos completos para permitir la auditoría de las selecciones.

## 7. Artefacto publicado

**Ruta:** `artifacts/predictions.json`

Contiene las nueve selecciones publicadas: tres instrumentos para cada uno de los tres horizontes.

La API sirve este artefacto guardado, sin ejecutar Spark en cada consulta.

Las puntuaciones representan valores de la estrategia y no deben interpretarse como probabilidades de rentabilidad.