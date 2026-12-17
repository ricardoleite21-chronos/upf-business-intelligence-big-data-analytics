"""Publicação do warehouse SQLite e datasets para as ferramentas de BI."""
import csv
import json
import sqlite3
import shutil
from datetime import date, timedelta
from pathlib import Path
from .generate import CAMPUSES, COURSES, CHANNELS, write_csv
from .pipeline import FACT_FIELDS

ROOT = Path(__file__).resolve().parents[1]


def date_rows():
    start = date(2023, 1, 1)
    for i in range(365):
        day = start + timedelta(days=i)
        yield int(day.strftime("%Y%m%d")), day.isoformat(), day.year, (day.month - 1)//3 + 1, day.month


def publish(fact, rejected, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    db = output / "education.sqlite"
    if db.exists():
        db.unlink()
    db_conn = sqlite3.connect(db)
    try:
        db_conn.executescript((ROOT / "sql/schema.sql").read_text())
        db_conn.executemany("INSERT INTO dim_date VALUES (?,?,?,?,?)", date_rows())
        db_conn.executemany("INSERT INTO dim_campus VALUES (?,?)", CAMPUSES)
        db_conn.executemany("INSERT INTO dim_course VALUES (?,?,?)", COURSES)
        db_conn.executemany("INSERT INTO dim_channel VALUES (?,?)", CHANNELS)
        db_conn.executemany("INSERT INTO fact_application VALUES (" + ",".join("?" for _ in FACT_FIELDS) + ")",
                            (tuple(row[c] for c in FACT_FIELDS) for row in fact.orderBy("application_id").toLocalIterator()))
        db_conn.commit()
        assert db_conn.execute("PRAGMA foreign_key_check").fetchall() == []
        assert db_conn.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        tables = ["dim_date", "dim_campus", "dim_course", "dim_channel", "fact_application", "vw_application_detail"]
        export = output / "exports"
        for table in tables:
            cur = db_conn.execute(f"SELECT * FROM {table} ORDER BY 1")
            write_csv(export / f"{table}.csv", [c[0] for c in cur.description], cur)
        # CSV de rejeições: conteúdo sintético, sem dados de pessoas.
        write_csv(output / "rejected.csv", rejected.columns,
                  (tuple(row) for row in rejected.orderBy("application_id","rejection_reason").toLocalIterator()))
        sql = (ROOT / "sql/analytics.sql").read_text()
        statements = [q.strip() for q in sql.split(";") if q.strip()]
        for i, statement in enumerate(statements, 1):
            cur = db_conn.execute(statement)
            write_csv(output / "olap" / f"query_{i:02d}.csv", [c[0] for c in cur.description], cur)
        # Cubo agregado para dashboard local, sem granularidade de inscrição.
        db_conn.row_factory = sqlite3.Row
        rows = [dict(r) for r in db_conn.execute("""SELECT month,campus,course,channel,
          COUNT(*) applications,SUM(enrolled) enrollments,SUM(dropped) dropouts,SUM(active) active,
          SUM(billed_cents) billed_cents,SUM(paid_cents) paid_cents,SUM(outstanding_cents) outstanding_cents
          FROM vw_application_detail GROUP BY month,campus,course,channel ORDER BY month,campus,course,channel""")]
        dashboard = output / "dashboard"
        shutil.copytree(ROOT / "dashboard", dashboard, dirs_exist_ok=True)
        payload = json.dumps(rows,ensure_ascii=False,separators=(",",":"))
        (dashboard / "dataset.js").write_text("window.EDUCATION_DATA = " + payload + ";\n", encoding="utf-8")
        return {"warehouse_rows": db_conn.execute("SELECT COUNT(*) FROM fact_application").fetchone()[0],
                "cube_rows": len(rows), "foreign_key_check": "ok", "integrity_check": "ok",
                "executed_sql_queries": len(statements)}
    finally:
        db_conn.close()
