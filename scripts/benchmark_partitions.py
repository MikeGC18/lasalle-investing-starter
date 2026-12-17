
import json
import shutil
import statistics
import time
from pathlib import Path

from pyspark.sql import SparkSession, functions as F

ROOT = Path("/workspace")
PARTITIONED = ROOT / "lake/clean/prices"
TEMP = ROOT / "lake/benchmark/unpartitioned"
REPORT = ROOT / "reports/partition_benchmark.json"
REPETITIONS = 5


def measure(spark, path, partitioned):
    start = time.perf_counter()

    df = spark.read.parquet(str(path))

    if partitioned:
        df = df.filter(
            (F.col("year") == 2026) &
            (F.col("month") == 10)
        )
    else:
        df = df.filter(
            (F.year("date") == 2026) &
            (F.month("date") == 10)
        )

    result = df.orderBy("ticker", "date").collect()
    elapsed = time.perf_counter() - start

    return result, elapsed


def main():
    if not PARTITIONED.exists():
        raise FileNotFoundError("No existe el Parquet particionado.")

    if TEMP.exists():
        shutil.rmtree(TEMP)

    spark = (
        SparkSession.builder
        .master("local[2]")
        .appName("LaSalle-Partition-Benchmark")
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.sql.shuffle.partitions", "2")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")

    try:
        # Copia temporal de los datos, sin particionar.
        original = spark.read.parquet(str(PARTITIONED))
        original.write.mode("overwrite").parquet(str(TEMP))

        # Calentamiento inicial para reducir el efecto de arranque.
        measure(spark, PARTITIONED, True)
        measure(spark, TEMP, False)

        partitioned_times = []
        unpartitioned_times = []

        partitioned_rows = None
        unpartitioned_rows = None

        for iteration in range(REPETITIONS):
            rows_p, time_p = measure(spark, PARTITIONED, True)
            rows_u, time_u = measure(spark, TEMP, False)

            partitioned_times.append(time_p)
            unpartitioned_times.append(time_u)

            partitioned_rows = rows_p
            unpartitioned_rows = rows_u

            print(
                f"Repetición {iteration + 1}: "
                f"particionado={time_p:.4f}s, "
                f"sin particionar={time_u:.4f}s"
            )

        equivalent = [
            row.asDict(recursive=True) for row in partitioned_rows
        ] == [
            row.asDict(recursive=True) for row in unpartitioned_rows
        ]

        if not equivalent:
            raise ValueError("Las lecturas no devuelven los mismos datos.")

        report = {
            "period": "2026-10",
            "repetitions": REPETITIONS,
            "records": len(partitioned_rows),
            "partitioned_seconds": partitioned_times,
            "unpartitioned_seconds": unpartitioned_times,
            "partitioned_median_seconds": statistics.median(partitioned_times),
            "unpartitioned_median_seconds": statistics.median(unpartitioned_times),
            "results_equivalent": equivalent,
            "environment": "Apache Spark 3.5.6, local[2]",
            "note": "Tiempos orientativos; pueden verse afectados por la caché y el tamaño reducido del snapshot."
        }

        REPORT.parent.mkdir(parents=True, exist_ok=True)
        REPORT.write_text(
            json.dumps(report, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8"
        )

        print(json.dumps(report, indent=2, ensure_ascii=False))
        print("Informe guardado en:", REPORT)

    finally:
        spark.stop()


if __name__ == "__main__":
    main()
