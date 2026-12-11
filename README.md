# MET — Mohamed Expense Tracker

A modular, command-line personal finance manager built with Python as part of the [roadmap.sh](https://roadmap.sh/backend) Backend Developer learning path. `MET` lets you track expenses and income, enforce monthly spending limits, inspect category analytics, and export structured CSV reports directly from any terminal directory.

## 🔗 Project Links

* **Repository URL:** [GitHub Repository](https://github.com/benm07amed48-netizen/Expense_Tracker)
* **Challenge Page:** [roadmap.sh - Expense Tracker](https://roadmap.sh/projects/expense-tracker)

## ✨ Features

* **Global CLI Executable (`MET`):** Packaged via `pyproject.toml` so you can invoke `MET` (or `met`) from any directory without manual shell aliases.
* **Complete Transaction Lifecycle:** Add, update, delete, filter, sort, and clear expense or income records with short command aliases (`a`, `u`, `d`, `l`, `c`, `b`, `e`, `s`).
* **Smart Monthly Budget Tracking:** Automatically tracks monthly spending against a configurable limit, resets monthly totals at the start of a new month, and triggers threshold warnings.
* **Detailed Financial Summaries:** Computes available balance, free spending, budget utilization percentage, category shares (`wants`, `needs`, `investments`, `income`), average expense, and highest single expense.
* **CSV Persistence & Report Export:** Automatically persists records locally in CSV format and exports clean, structured financial summary and itemized transaction reports to any target directory.
* **Structured Error & Warning System:** Custom `AppError` exception hierarchy and queued warning codes (`1xx`–`4xx`) for clear, non-destructive CLI feedback.

## 🛠️ Tech Stack

* **Python 3.14** (`argparse`, `csv`, `datetime`, `os`, `functools`)
* **pyfiglet** (CLI ASCII banner formatting)
* **Setuptools (`pyproject.toml`)** (Editable package installation & `MET` entry point)
* **Git & GitHub** (Version Control)

## 📁 Project Structure

```text
expense-tracker/
├── expense_tracker/
│   ├── commands/          # CLI command handlers & display formatters
│   ├── models/
│   │   ├── __init__.py
│   │   └── classes.py     # Expense data model & custom AppError definitions
│   ├── services/
│   │   ├── __init__.py
│   │   └── tools.py       # Core business logic, decorators, CSV I/O, analytics & export
│   ├── __init__.py
│   ├── __main__.py        # Entry point for `python -m expense_tracker`
│   └── cli.py             # Argument parser & main execution lifecycle
├── pyproject.toml         # Package metadata & `MET` console script configuration
├── LICENSE
└── README.md
```

## ⚙️ Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/benm07amed48-netizen/expense-tracker.git
   cd expense-tracker
   ```

2. **Install the package globally in editable mode:**
   ```bash
   pip install -e .
   ```
   This registers the `MET` command in your Python `Scripts` path so it works from anywhere in your terminal (Cmder, PowerShell, CMD, Bash, or Zsh).

## 🚀 Usage & Commands

On first run, `MET` prompts you to initialize your current balance and monthly spending limit (in `DA`).

### Command Reference

| Command | Alias | Description |
| :--- | :---: | :--- |
| `MET add` | `a` | Record a new expense or income transaction |
| `MET update` | `u` | Modify an existing transaction by ID |
| `MET delete` | `d` | Remove one or more transactions by ID |
| `MET list` | `l` | Display, filter, and sort recorded transactions |
| `MET summary` | `s` | View financial summary and category breakdown |
| `MET budget` | `b` | View current budget status or set a new monthly limit |
| `MET export` | `e` | Export filtered summary and records to a CSV report |
| `MET clear` | `c` | Erase all stored records (requires typing `CLEAR` unless `-f` is passed) |

### Examples

* **Add an expense:**
  ```bash
  MET add -n 1500 --category needs --description Grocery shopping
  ```
* **Add an income entry:**
  ```bash
  MET add -n 45000 --category income -i --description Monthly salary
  ```
* **List transactions from the past month sorted by highest amount with extra details:**
  ```bash
  MET list --period month --sort amount -r -d
  ```
* **Update an existing transaction:**
  ```bash
  MET update --id 1112ob8i -n 250 --description Updated snack cost
  ```
* **Delete one or multiple transactions:**
  ```bash
  MET delete --id 1112ob8i
  ```
* **View financial summary (filtered by category or timeframe):**
  ```bash
  MET summary --category wants --period month
  ```
* **Check or update monthly spending limit:**
  ```bash
  MET budget
  MET budget --limit 25000
  ```
* **Export a CSV report to a target folder:**
  ```bash
  MET export --dir ./reports --period year --sort amount
  ```
* **Clear all records:**
  ```bash
  MET clear
  ```
