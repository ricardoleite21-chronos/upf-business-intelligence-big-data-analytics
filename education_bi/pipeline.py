"""Pipeline Spark real: ingestão, validação, deduplicação, e fato dimensional."""
import os
from pathlib import Path
from .generate import FIELDS, CAMPUSES, COURSES, CHANNELS

FACT_FIELDS = (*FIELDS, "date_key", "enrolled", "dropped", "active", "outstanding_cents")


def make_spark():
    from pyspark.sql import SparkSession
    os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")
    spark = (SparkSession.builder.master("local[2]").appName("education-intelligence")
             .config("spark.ui.enabled", "false")
             .config("spark.sql.shuffle.partitions", "4")
             .config("spark.sql.session.timeZone", "UTC")
             .config("spark.driver.bindAddress", "127.0.0.1")
             .getOrCreate())
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def transform(spark, raw_path):
    """Retorna DataFrames (fato, rejeitados, métricas). Não descarta conflito silenciosamente."""
    from pyspark.sql import functions as F
    raw = spark.read.option("header", True).csv(str(Path(raw_path).resolve()))
    if raw.columns != list(FIELDS):
        raise ValueError("Cabeçalho CSV incompatível")
    raw = raw.select(*[F.trim(F.col(c)).alias(c) for c in FIELDS]).cache()
    raw_count = raw.count()
    distinct = raw.dropDuplicates(list(FIELDS)).cache()
    distinct_count = distinct.count()
    conflicts = distinct.groupBy("application_id").count().filter(F.col("count") > 1).select("application_id")
    tagged = (distinct.join(conflicts.withColumn("conflict", F.lit(True)), "application_id", "left")
              .withColumn("parsed_date", F.expr("try_cast(application_date as date)"))
              .withColumn("campus_num", F.expr("try_cast(campus_id as int)"))
              .withColumn("course_num", F.expr("try_cast(course_id as int)"))
              .withColumn("channel_num", F.expr("try_cast(channel_id as int)"))
              .withColumn("billed_num", F.expr("try_cast(billed_cents as bigint)"))
              .withColumn("paid_num", F.expr("try_cast(paid_cents as bigint)")))
    reason = (
        F.when(F.col("application_id").isNull() | ~F.col("application_id").rlike("^[A-Z0-9]{1,24}$"), "INVALID_ID")
        .when(F.col("conflict") == True, "CONFLICTING_ID")  # noqa: E712
        .when(F.col("parsed_date").isNull() | ~F.col("application_date").rlike(r"^2023-[0-9]{2}-[0-9]{2}$")
              | (F.year("parsed_date") != 2023), "INVALID_DATE")
        .when(F.col("campus_num").isNull() | ~F.col("campus_num").isin([x[0] for x in CAMPUSES]), "INVALID_CAMPUS")
        .when(F.col("course_num").isNull() | ~F.col("course_num").isin([x[0] for x in COURSES]), "INVALID_COURSE")
        .when(F.col("channel_num").isNull() | ~F.col("channel_num").isin([x[0] for x in CHANNELS]), "INVALID_CHANNEL")
        .when(F.col("status").isNull() | ~F.col("status").isin("ACTIVE", "DROPPED", "NOT_ENROLLED"), "INVALID_STATUS")
        .when(F.col("billed_num").isNull() | F.col("paid_num").isNull()
              | ~F.col("billed_cents").rlike("^[0-9]+$") | ~F.col("paid_cents").rlike("^[0-9]+$")
              | (F.col("paid_num") > F.col("billed_num")) | (F.col("billed_num") > 100_000_000), "INVALID_AMOUNT")
        .when((F.col("status") == "NOT_ENROLLED") & (F.col("billed_num") != 0), "NON_ENROLLED_BILLING")
        .otherwise(F.lit(None).cast("string")))
    tagged = tagged.withColumn("rejection_reason", reason).cache()
    rejected = tagged.filter(F.col("rejection_reason").isNotNull()).select(*FIELDS, "rejection_reason")
    fact = (tagged.filter(F.col("rejection_reason").isNull())
            .select("application_id", F.date_format("parsed_date","yyyy-MM-dd").alias("application_date"),
                    F.col("campus_num").alias("campus_id"), F.col("course_num").alias("course_id"),
                    F.col("channel_num").alias("channel_id"), "status", F.col("billed_num").alias("billed_cents"),
                    F.col("paid_num").alias("paid_cents"))
            .withColumn("date_key", F.regexp_replace("application_date","-","").cast("int"))
            .withColumn("enrolled", (F.col("status") != "NOT_ENROLLED").cast("int"))
            .withColumn("dropped", (F.col("status") == "DROPPED").cast("int"))
            .withColumn("active", (F.col("status") == "ACTIVE").cast("int"))
            .withColumn("outstanding_cents", F.col("billed_cents") - F.col("paid_cents")))
    fact = fact.cache()
    accepted, rejects = fact.count(), rejected.count()
    metrics = {"input_rows":raw_count, "distinct_rows":distinct_count, "exact_duplicates":raw_count-distinct_count,
               "accepted":accepted, "rejected":rejects}
    if raw_count != accepted + rejects + metrics["exact_duplicates"]:
        raise RuntimeError("Reconciliação de volume falhou")
    if fact.select("application_id").distinct().count() != accepted:
        raise RuntimeError("Grão do fato violado")
    return fact, rejected, metrics
