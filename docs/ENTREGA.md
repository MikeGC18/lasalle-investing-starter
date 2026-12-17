# Guía de ejecución y entrega — LaSalle Investing RA1

## 1. Descripción del proyecto

Este proyecto implementa un flujo de datos financieros para tres instrumentos:

- Tesla (`TSLA`).
- Xiaomi (`1810.HK`).
- Apple (`AAPL`).

El objetivo es descargar y conservar datos originales, procesarlos mediante Apache Spark, almacenarlos en un Data Lake y publicar una selección de candidatos a través de una API.

## 2. Requisitos previos

Se necesita disponer de:

- Python 3.11.
- uv.
- Docker Desktop con Docker Compose.
- Git.
- Acceso a Internet para realizar nuevas descargas.

## 3. Instalación

Clonar el repositorio:

```bash
git clone URL_DEL_REPOSITORIO
cd lasalle-investing-starter
```

Instalar las dependencias:

```bash
uv sync --locked --python 3.11 --group etl
```

Comprobar la configuración en `config.toml`:

```toml
student = "NOMBRE DEL ESTUDIANTE"
tickers = ["TSLA", "1810.HK", "AAPL"]
```

## 4. Descarga y conservación de datos

Para descargar un nuevo snapshot:

```bash
uv run python download.py --start 2026-04-01 --end 2026-10-22
```

Los datos originales se guardan en una nueva carpeta de `lake/raw/yahoo/`.

Cada descarga conserva su manifiesto y los hashes SHA-256 para verificar la integridad.

No se deben modificar manualmente los ficheros RAW.

## 5. Ejecución del ETL

Ejecutar el procesamiento mediante Docker Compose:

```bash
docker compose run --rm etl
```

El proceso:

1. Lee los datos RAW.
2. Verifica los hashes de los ficheros.
3. Comprueba duplicados y valores inválidos.
4. Calcula características financieras mediante PySpark.
5. Guarda los precios en `lake/clean/prices/`.
6. Guarda las características en `lake/curated/features/`.
7. Relee los datos Parquet y comprueba el recuento.
8. Genera `reports/quality.json`.

## 6. Publicación de resultados

Ejecutar:

```bash
uv run python publish.py
```

El publicador genera:

- `reports/selection.json`.
- `artifacts/predictions.json`.

La selección contiene tres horizontes: 1W, 1M y 3M, con tres candidatos por horizonte.

No se debe editar manualmente el artefacto publicado.

## 7. Ejecución de la API

Arrancar la API localmente:

```bash
uv run uvicorn app:app --reload
```

Endpoints disponibles:

- `http://127.0.0.1:8000/api/health`
- `http://127.0.0.1:8000/api/predictions`

La API consulta el artefacto persistido y no ejecuta Spark durante las peticiones.

## 8. Pruebas automatizadas

Ejecutar:

```bash
uv run pytest -v
```

Las pruebas comprueban:

- Configuración del universo y reproducibilidad.
- Bloqueo ante empresas o puntuaciones inválidas.
- Protección del último artefacto publicado.
- Lectura del resultado mediante la API.
- Detección de cambios en los RAW mediante SHA-256.
- Disponibilidad del snapshot y de la API.

## 9. Evidencias de ejecución

Para esta entrega se han obtenido los siguientes resultados:

| Evidencia | Resultado |
|---|---|
| Instrumentos procesados | 3 |
| Filas de precios limpias | 422 |
| Motor de procesamiento | PySpark |
| Filas releídas desde Parquet | 422 |
| Particionado CLEAN | Año y mes |
| Particionado CURATED | Fecha del snapshot |
| Candidatos evaluados | 9 |
| Pruebas automatizadas | 6 superadas |
| Reprocesamiento | Ejecutado correctamente |
| Integridad RAW | Hashes SHA-256 coincidentes |
| API | Consultas y persistencia comprobadas |

## 10. Estructura principal

```text
lasalle-investing-starter/
├── artifacts/
│   └── predictions.json
├── docs/
│   ├── DICCIONARIO.md
│   ├── ENTREGA.md
│   └── FUENTES.md
├── lake/
│   ├── raw/
│   ├── clean/
│   └── curated/
├── reports/
│   ├── quality.json
│   └── selection.json
├── tests/
├── app.py
├── common.py
├── config.toml
├── download.py
├── etl_spark.py
├── prepare.py
└── publish.py
```

## 11. Reproducibilidad y conservación

El snapshot RAW utilizado se conserva para permitir la repetición del procesamiento.

El manifiesto y los hashes SHA-256 permiten verificar que los ficheros originales no han sido modificados.

La ejecución repetida del ETL permite comprobar la estabilidad de los recuentos y la relectura de Parquet.

La primera versión de los resultados debe conservarse como referencia para las siguientes fases del proyecto.   

## Benchmark de particionado

Se comparó la lectura de los datos de octubre de 2026 con dos estructuras:
- Datos Parquet particionados por año y mes.
- Datos Parquet sin particionar.

La prueba se ejecutó con Apache Spark 3.5.6 en modo `local[2]`, realizando cinco repeticiones sobre los mismos datos.

**Resultados:**
- Registros recuperados: 46.
- Mediana con particionado: 1,542 segundos.
- Mediana sin particionado: 0,650 segundos.
- Resultados equivalentes: sí.

En este snapshot reducido, la lectura sin particionar fue más rápida. Por tanto, no se afirma que el particionado haya mejorado el tiempo de consulta en esta prueba. Se mantiene la partición por año y mes por su utilidad para organizar los datos y facilitar consultas selectivas a mayor escala.

Los tiempos son orientativos y pueden verse afectados por la caché y el reducido volumen de datos.

El resultado detallado se conserva en `reports/partition_benchmark.json`.

El proceso se reproduce mediante:

```powershell
docker compose run --rm --entrypoint /opt/spark/bin/spark-submit etl --master local[2] /workspace/scripts/benchmark_partitions.py
```

## Prueba de fallo controlado y conservación

Se ejecutó la prueba automatizada:

`uv run pytest -v -k controlled_failure`

Resultado: 1 prueba superada.

La prueba utiliza archivos temporales para simular una modificación de un fichero RAW. El control SHA-256 detecta la alteración y rechaza su lectura. También se comprueba que el artefacto publicado anteriormente permanece intacto.

Después de la prueba se verificó el estado real del Data Lake:

- Registros CLEAN: 422.
- Registros Parquet releídos: 422.
- Fecha de snapshot: 2026-10-22.

Los recuentos y la fecha se mantuvieron sin cambios. La prueba demuestra la detección de alteraciones RAW y la conservación del artefacto anterior; no simula un fallo durante la escritura de Parquet por Spark.

## 12. Despliegue externo de la API mediante HTTPS

La API se ha desplegado en Render mediante un servicio web basado en Docker, conectado al repositorio GitHub del proyecto.

**Configuración del despliegue:**

- Plataforma: Render.
- Repositorio: `MikeGC18/lasalle-investing-starter`.
- Rama: `main`.
- Entorno: Docker.
- Plan: Free.
- Puerto de servicio: 8000.
- Imagen construida a partir del `Dockerfile` del repositorio.

**URL pública:**

https://lasalle-investing-starter-n2wb.onrender.com

**Endpoints publicados:**

- `/api/health`: devuelve el estado de la API, el estudiante y la fecha de generación.
- `/api/predictions`: devuelve las nueve selecciones publicadas para los horizontes 1W, 1M y 3M.

**Pruebas realizadas:**

| Comprobación | Resultado |
|---|---|
| Despliegue del servicio | Correcto |
| Acceso mediante HTTPS | Correcto |
| Endpoint `/api/health` | Respuesta correcta |
| Endpoint `/api/predictions` | Nueve selecciones disponibles |
| Acceso desde un móvil mediante datos móviles | Correcto |
| Reinicio manual del servicio en Render | Correcto |
| Conservación de las nueve selecciones tras el reinicio | Correcto |
| Conservación de `generated_at` tras el reinicio | Correcto |

Tras el reinicio manual del servicio, el endpoint `/api/predictions` siguió devolviendo las mismas nueve selecciones y el mismo valor de `generated_at`: `2026-12-17T18:33:29.426232+00:00`.

**Consideración sobre persistencia:** el servicio utiliza el plan gratuito de Render, que no dispone de disco persistente. El artefacto `artifacts/predictions.json` está incluido en la imagen Docker construida desde el repositorio. La prueba demuestra que el resultado incluido en esa imagen sigue disponible después de reiniciar el servicio. No demuestra persistencia de archivos modificados durante la ejecución ni de cambios realizados en el sistema de archivos efímero.




