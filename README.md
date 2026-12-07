# GitHub Actions Basic Project

Learn how GitHub Actions runs a Python app and its tests on an Ubuntu runner.

## 1. Run locally

Install Git and Python 3.12. Run these commands from the repository root after cloning.

```bash
git clone https://github.com/atulkamble/github-actions-basic-project.git
cd github-actions-basic-project
python -m venv .venv
```

Activate the virtual environment with `source .venv/bin/activate` on macOS or Linux, or `.\.venv\Scripts\Activate.ps1` in PowerShell. If your system uses `python3`, use it to create the environment.

```bash
python -m pip install -r requirements.txt
python src/main.py
python -m pytest -q
```

Expected results are `2 + 3 = 5` and `1 passed`.

## 2. Run on GitHub

In your repository or fork, open **Actions → Python CI → Run workflow**, select `main`, and run it. Enable workflows first if GitHub prompts you on a fork.

The workflow also runs on pushes to `main` and on pull requests targeting `main`. Open a run and select the **test** job to see checkout, Python setup, dependency installation, app output, and test results.

## 3. Demonstrate a failed check

On a practice branch in your fork, change `return a + b` to `return a - b` in `src/main.py`. Push the change and open a pull request targeting your fork's `main`. The **Run tests** step fails because the result is `-1` and the test expects `5`. Restore the addition and push again to see the check pass.

| File | Purpose |
| --- | --- |
| `.github/workflows/ci.yml` | Defines the triggers, runner, and steps |
| `src/main.py` | Runs the addition example |
| `tests/test_main.py` | Verifies the addition result |
| `requirements.txt` | Pins the pytest version |
