"""Geração reproduzível de dados exclusivamente fictícios."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

FIELDS = ("application_id", "application_date", "campus_id", "course_id",
          "channel_id", "status", "billed_cents", "paid_cents")
CAMPUSES = [(1, "Campus Norte"), (2, "Campus Sul"), (3, "Campus Centro")]
COURSES = [(1, "Ciência de Dados", "Bacharelado"), (2, "Administração", "Bacharelado"),
           (3, "Sistemas de Informação", "Bacharelado"), (4, "Análise de Sistemas", "Tecnólogo"),
           (5, "Pedagogia", "Licenciatura"), (6, "Engenharia de Produção", "Bacharelado")]
CHANNELS = [(1, "Orgânico"), (2, "Mídia paga"), (3, "Indicação"), (4, "Parceiros")]


def write_csv(path, fields, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow(fields)
        writer.writerows(rows)


def generate(path, count=4800, seed=2023, inject=True):
    if not 10 <= count <= 500_000:
        raise ValueError("count deve estar entre 10 e 500000")
    rng = random.Random(seed)
    rows = []
    for i in range(1, count + 1):
        d = date(2023, 1, 1) + timedelta(days=rng.randrange(365))
        campus = rng.choice(CAMPUSES)[0]
        course = rng.choice(COURSES)[0]
        channel = rng.choice(CHANNELS)[0]
        converted = rng.random() < (0.51 + 0.035 * campus + (0.09 if d.month in (1, 2, 7, 8) else 0))
        dropped = converted and rng.random() < (0.11 + 0.025 * (course == 6))
        status = "DROPPED" if dropped else ("ACTIVE" if converted else "NOT_ENROLLED")
        billed = rng.choice([45000, 65000, 85000, 115000]) * rng.randint(1, 5) if converted else 0
        paid = int(billed * rng.choice([0, .5, .8, 1, 1, 1, 1])) if converted else 0
        rows.append((f"A{i:07d}", d.isoformat(), campus, course, channel, status, billed, paid))
    if inject:
        rows += [rows[0], rows[1], rows[2]]
        bad = list(rows[3]); bad[0] = "BAD001"; bad[1] = "2023-02-30"; rows.append(bad)
        bad = list(rows[4]); bad[0] = "BAD002"; bad[2] = 99; rows.append(bad)
        bad = list(rows[5]); bad[0] = "BAD003"; bad[6] = -1; rows.append(bad)
        bad = list(rows[6]); bad[0] = "BAD004"; bad[5] = "INVALID"; rows.append(bad)
        # Conflito: todas as versões da mesma inscrição devem ser rejeitadas.
        bad = list(rows[7]); bad[0] = "CONFLICT01"; rows.append(bad)
        bad2 = list(bad); bad2[3] = (int(bad2[3]) % len(COURSES)) + 1; rows.append(bad2)
    write_csv(path, FIELDS, rows)
    return len(rows)
