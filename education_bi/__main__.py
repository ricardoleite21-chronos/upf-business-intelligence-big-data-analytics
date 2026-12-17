"""Execução local reproduzível, sem credenciais ou dependências cloud."""
import argparse
import hashlib
import json
import time
from pathlib import Path
from .generate import generate, write_csv
from .pipeline import make_spark, transform
from .warehouse import publish


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--count",type=int,default=4800)
    ap.add_argument("--seed",type=int,default=2023)
    ap.add_argument("--output",type=Path,default=Path("output"))
    opts = ap.parse_args()
    out = opts.output.resolve()
    out.mkdir(parents=True,exist_ok=True)
    raw = out / "bronze" / "applications.csv"
    t = time.perf_counter()
    generate(raw,opts.count,opts.seed)
    spark = make_spark()
    try:
        fact, rejected, metrics = transform(spark,raw)
        # Silver: fatos limpos, Parquet real. Gold: data warehouse e cubos.
        fact.write.mode("overwrite").parquet(str(out / "silver" / "application"))
        from pyspark.sql import functions as F
        enriched = fact.withColumn("month", F.month(F.to_date("application_date")))
        for name, cube in [("rollup", enriched.rollup("campus_id","course_id").agg(
                F.grouping_id().alias("grouping_id"),F.count("*").alias("applications"),F.sum("enrolled").alias("enrollments"))),
                ("cube", enriched.cube("campus_id","month").agg(
                F.grouping_id().alias("grouping_id"),F.count("*").alias("applications"),F.sum("enrolled").alias("enrollments")))]:
            ordered = cube.orderBy("grouping_id",*([c for c in cube.columns if c not in ("grouping_id","applications","enrollments")]))
            write_csv(out / "olap" / f"spark_{name}.csv",ordered.columns,(tuple(r) for r in ordered.toLocalIterator()))
        metrics.update(publish(fact,rejected,out))
        metrics.update({"spark_version":spark.version, "seed":opts.seed,
          "raw_sha256":hashlib.sha256(raw.read_bytes()).hexdigest(),
          "elapsed_seconds":round(time.perf_counter()-t,2), "mode":"local[2]", "synthetic":True})
        (out / "quality.json").write_text(json.dumps(metrics,indent=2,ensure_ascii=False)+"\n")
        print(json.dumps(metrics,indent=2,ensure_ascii=False))
    finally:
        spark.stop()


if __name__=="__main__":
    main()
