"""Validação do pipeline executado e do contrato das entregas."""
import csv
import hashlib
import json
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from education_bi.generate import generate, FIELDS
from education_bi.warehouse import date_rows

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.getenv("BI_OUTPUT", ROOT / "examples/run"))


def csv_rows(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


class TestGenerator(unittest.TestCase):
    def test_reproducible(self):
        with tempfile.TemporaryDirectory() as d:
            a,b=Path(d)/"a.csv",Path(d)/"b.csv"
            self.assertEqual(generate(a,100,23),109)
            generate(b,100,23)
            self.assertEqual(a.read_bytes(),b.read_bytes())

    def test_no_injections(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"data.csv"
            self.assertEqual(generate(path,10,23,False),10)
            self.assertEqual(len(csv_rows(path)),10)

    def test_count_guard(self):
        with self.assertRaises(ValueError):
            generate("unused.csv",0)

    def test_calendar(self):
        rows=list(date_rows())
        self.assertEqual(len(rows),365)
        self.assertEqual(rows[0],(20230101,"2023-01-01",2023,1,1))
        self.assertEqual(rows[-1],(20231231,"2023-12-31",2023,4,12))


class TestExecutedPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db=sqlite3.connect(OUT/"education.sqlite")
        cls.metrics=json.loads((OUT/"quality.json").read_text())
        cls.db.execute("PRAGMA foreign_keys=ON")

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def test_reconciliation(self):
        m=self.metrics
        self.assertEqual(m["input_rows"],m["accepted"]+m["rejected"]+m["exact_duplicates"])
        self.assertEqual(m["exact_duplicates"],3)
        self.assertEqual(m["rejected"],6)
        self.assertEqual(m["accepted"],m["input_rows"]-9)

    def test_integrity(self):
        self.assertEqual(self.db.execute("PRAGMA integrity_check").fetchone()[0],"ok")
        self.assertEqual(self.db.execute("PRAGMA foreign_key_check").fetchall(),[])

    def test_grain(self):
        actual=self.db.execute("SELECT COUNT(*),COUNT(DISTINCT application_id) FROM fact_application").fetchone()
        self.assertEqual(actual,(self.metrics["accepted"],)*2)

    def test_status_flags(self):
        vals=self.db.execute("SELECT COUNT(*) FROM fact_application WHERE enrolled!=active+dropped OR active+dropped>1").fetchone()[0]
        self.assertEqual(vals,0)

    def test_amounts(self):
        vals=self.db.execute("SELECT COUNT(*) FROM fact_application WHERE paid_cents>billed_cents OR billed_cents-paid_cents!=outstanding_cents OR paid_cents<0").fetchone()[0]
        self.assertEqual(vals,0)

    def test_no_non_enrolled_billing(self):
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM fact_application WHERE enrolled=0 AND billed_cents!=0").fetchone()[0],0)

    def test_rejection_reasons(self):
        rows=csv_rows(OUT/"rejected.csv")
        self.assertEqual({r["rejection_reason"] for r in rows},
                         {"INVALID_DATE","INVALID_CAMPUS","INVALID_AMOUNT","INVALID_STATUS","CONFLICTING_ID"})
        self.assertEqual(sum(r["rejection_reason"]=="CONFLICTING_ID" for r in rows),2)

    def test_conflicting_id_absent(self):
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM fact_application WHERE application_id='CONFLICT01'").fetchone()[0],0)

    def test_source_hash(self):
        self.assertEqual(hashlib.sha256((OUT/"bronze/applications.csv").read_bytes()).hexdigest(),self.metrics["raw_sha256"])

    def test_dimensions(self):
        for table,size in [("dim_date",365),("dim_campus",3),("dim_course",6),("dim_channel",4)]:
            self.assertEqual(self.db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0],size)

    def test_kpis(self):
        r=csv_rows(OUT/"olap/query_01.csv")[0]
        self.assertEqual(int(r["applications"]),self.metrics["accepted"])
        self.assertEqual(int(r["enrollments"]),int(r["active_students"])+int(r["dropouts"]))
        self.assertAlmostEqual(float(r["billed_brl"]),float(r["received_brl"])+float(r["outstanding_brl"]),places=2)
        self.assertAlmostEqual(float(r["conversion_pct"]),100*int(r["enrollments"])/int(r["applications"]),places=2)

    def test_sql_rollup(self):
        rows=csv_rows(OUT/"olap/query_05.csv")
        self.assertEqual(sum(int(r["applications"]) for r in rows if r["level"]=="MONTH"),self.metrics["accepted"])
        self.assertEqual(sum(int(r["applications"]) for r in rows if r["level"]=="YEAR"),self.metrics["accepted"])

    def test_spark_rollup_and_cube(self):
        for name,group in [("rollup","3"),("cube","3")]:
            rows=csv_rows(OUT/"olap"/f"spark_{name}.csv")
            total=[r for r in rows if r["grouping_id"]==group]
            self.assertEqual(len(total),1)
            self.assertEqual(int(total[0]["applications"]),self.metrics["accepted"])

    def test_dashboard_aggregates(self):
        payload=(OUT/"dashboard/dataset.js").read_text()
        rows=json.loads(payload.removeprefix("window.EDUCATION_DATA = ").strip().removesuffix(";"))
        self.assertEqual(sum(r["applications"] for r in rows),self.metrics["accepted"])
        self.assertEqual(sum(r["paid_cents"] for r in rows),self.db.execute("SELECT SUM(paid_cents) FROM fact_application").fetchone()[0])

    def test_bi_exports(self):
        rows=csv_rows(OUT/"exports/fact_application.csv")
        self.assertEqual(len(rows),self.metrics["accepted"])
        self.assertEqual(len(csv_rows(OUT/"exports/vw_application_detail.csv")),len(rows))

    def test_real_parquet(self):
        parts=list((OUT/"silver/application").glob("*.parquet"))
        self.assertTrue(parts)
        self.assertEqual(parts[0].read_bytes()[:4],b"PAR1")

    def test_warehouse_constraints(self):
        self.db.execute("SAVEPOINT check_invalid")
        try:
            with self.assertRaises(sqlite3.IntegrityError):
                self.db.execute("UPDATE fact_application SET paid_cents=billed_cents+1 WHERE application_id=(SELECT MIN(application_id) FROM fact_application)")
        finally:
            self.db.execute("ROLLBACK TO check_invalid")
            self.db.execute("RELEASE check_invalid")

    def test_certification_file(self):
        p=ROOT/"docs/assets/certificado-upf-redigido.png"
        self.assertTrue(p.is_file())
        self.assertEqual(p.read_bytes()[:8],b"\x89PNG\r\n\x1a\n")


if __name__=="__main__":
    unittest.main()
