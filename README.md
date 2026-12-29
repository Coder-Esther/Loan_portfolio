# Loan portfolio health

How healthy is a digital lender's loan book? This project measures how much is
overdue, whether it is improving, and which loans drive it. It uses Xente loan
data from Uganda (amounts in UGX) and is written mostly in SQL with DuckDB.

**Status:** Stage 11 of 12 (Power BI files) complete. The write-up comes next.

## Folders

| Folder | Contents |
|---|---|
| `data/raw/` | Original files, not in Git |
| `assumptions/` | Loss rates you can change |
| `sql/` | SQL scripts, run in number order |
| `powerbi/` | DAX measures and dashboard guide |
| `tests/` | Automated checks |
| `docs/` | Decisions, cleaning log, data model, definitions and findings |

## Setup (Windows PowerShell)

Download the data first: see `data/raw/README.md`.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
.\.venv\Scripts\python.exe -m pytest
```
