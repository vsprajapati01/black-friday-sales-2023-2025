"""Run sql/questions.sql against the cleaned data with DuckDB (SQLite dialect).
Writes sql/answers.md with all 10 answers. Run: python3 python/run_sql.py
"""
import duckdb, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
con = duckdb.connect()
con.execute(f"CREATE TABLE purchases AS SELECT * FROM read_csv('{ROOT}/data/purchases_clean.csv', header=true)")
# DuckDB booleans are true/false; the starter queries use 1/0 comparisons in places.
# Cast the two flag columns to INTEGER so the SQLite-style queries run unchanged.
con.execute("ALTER TABLE purchases ALTER COLUMN coupon_used SET DATA TYPE INTEGER USING coupon_used::INTEGER")
con.execute("ALTER TABLE purchases ALTER COLUMN is_returned SET DATA TYPE INTEGER USING is_returned::INTEGER")
sql = (ROOT / "sql" / "questions.sql").read_text()
# DuckDB vs SQLite dialect notes (original questions.sql is untouched):
# - SQLite treats TRUE as 1, DuckDB needs an explicit cast for AVG(boolean).
# - SQLite integer division truncates, DuckDB / on integers is exact division.
sql = sql.replace("(discount_pct / 10) * 10", "(discount_pct // 10) * 10")
for ch in ("Web", "App", "Store"):
    sql = sql.replace(f"AVG(channel = '{ch}')", f"AVG((channel = '{ch}')::INTEGER)")
sql = sql.replace("AVG(payment_method = 'Buy now, pay later')",
                  "AVG((payment_method = 'Buy now, pay later')::INTEGER)")
# split on blank-line separated statements, strip comment lines
stmts, buf = [], []
for line in sql.splitlines():
    if line.strip().startswith("--"):
        continue
    buf.append(line)
    if line.strip().endswith(";"):
        stmts.append("\n".join(buf)); buf = []
out = ["# SQL Answers — Black Friday & Cyber Week Sales 2023-2025 (1,000-row sample)\n"]
for i, s in enumerate(stmts, 1):
    title = s.splitlines()[0].strip() if s.splitlines() else f"Q{i}"
    cur = con.execute(s)
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    out.append(f"## Q{i}\n```sql\n{s.strip()}\n```\n")
    out.append("| " + " | ".join(cols) + " |")
    out.append("| " + " | ".join("---" for _ in cols) + " |")
    for r in rows:
        out.append("| " + " | ".join(str(v) for v in r) + " |")
    out.append("")
    print(f"Q{i}: {len(rows)} rows")
(ROOT / "sql" / "answers.md").write_text("\n".join(out))
print("wrote sql/answers.md")
