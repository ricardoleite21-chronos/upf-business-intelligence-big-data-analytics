PRAGMA foreign_keys = ON;
CREATE TABLE dim_date (
 date_key INTEGER PRIMARY KEY, date_iso TEXT UNIQUE NOT NULL,
 year INTEGER NOT NULL, quarter INTEGER NOT NULL, month INTEGER NOT NULL
);
CREATE TABLE dim_campus (campus_id INTEGER PRIMARY KEY, campus TEXT NOT NULL);
CREATE TABLE dim_course (course_id INTEGER PRIMARY KEY, course TEXT NOT NULL, degree TEXT NOT NULL);
CREATE TABLE dim_channel (channel_id INTEGER PRIMARY KEY, channel TEXT NOT NULL);
CREATE TABLE fact_application (
 application_id TEXT PRIMARY KEY, application_date TEXT NOT NULL,
 campus_id INTEGER NOT NULL REFERENCES dim_campus(campus_id),
 course_id INTEGER NOT NULL REFERENCES dim_course(course_id),
 channel_id INTEGER NOT NULL REFERENCES dim_channel(channel_id),
 status TEXT NOT NULL CHECK (status IN ('ACTIVE','DROPPED','NOT_ENROLLED')),
 billed_cents INTEGER NOT NULL CHECK (billed_cents >= 0),
 paid_cents INTEGER NOT NULL CHECK (paid_cents BETWEEN 0 AND billed_cents),
 date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
 enrolled INTEGER NOT NULL CHECK (enrolled IN (0,1)),
 dropped INTEGER NOT NULL CHECK (dropped IN (0,1)),
 active INTEGER NOT NULL CHECK (active IN (0,1)),
 outstanding_cents INTEGER NOT NULL CHECK(outstanding_cents = billed_cents - paid_cents),
 CHECK (enrolled = dropped + active),
 CHECK ((status='ACTIVE' AND active=1) OR (status='DROPPED' AND dropped=1)
     OR (status='NOT_ENROLLED' AND enrolled=0 AND billed_cents=0))
);
CREATE INDEX ix_fact_date ON fact_application(date_key);
CREATE INDEX ix_fact_campus_course ON fact_application(campus_id, course_id);
CREATE INDEX ix_fact_channel ON fact_application(channel_id);
CREATE VIEW vw_application_detail AS
SELECT f.*, d.year, d.quarter, d.month, c.campus, co.course, co.degree, ch.channel
FROM fact_application f JOIN dim_date d ON f.date_key = d.date_key
JOIN dim_campus c ON f.campus_id = c.campus_id JOIN dim_course co ON f.course_id = co.course_id
JOIN dim_channel ch ON f.channel_id = ch.channel_id;
