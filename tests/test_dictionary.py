"""Every column of every CSV must be described in docs/DICIONARIO_DE_DADOS.md."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DICTIONARY = (ROOT / "docs" / "DICIONARIO_DE_DADOS.md").read_text(encoding="utf-8")


def test_every_csv_column_is_documented():
    missing = []
    for path in sorted((ROOT / "data").glob("*/*.csv")):
        assert f"## data/{path.parent.name}/{path.name}" in DICTIONARY, f"{path.name} has no section"
        with open(path, encoding="utf-8") as f:
            header = next(csv.reader(f))
        for column in header:
            if column and f"`{column}`" not in DICTIONARY:
                missing.append(f"{path.name}:{column}")
    assert not missing, f"undocumented columns: {missing}"
