"""Checks for the revision release: defaults match the paper, question lists, compressed CSV reading."""
import csv
import gzip
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

from common import read_csv  # noqa: E402
from src.modules.configuration import Configuration  # noqa: E402


def test_default_loop_budget_is_paper_default():
    # The paper uses L = 5 unless stated otherwise.
    assert Configuration().repair_loop_limit == 5


def test_default_temperatures():
    c = Configuration()
    assert c.temperature == 0.0
    assert c.extraction_temperature == 0.2


def test_question_id_lists():
    for name, n in (("hotpotqa_validation_first1000.csv", 1000), ("2wikimultihopqa_validation_first200.csv", 200)):
        rows = list(csv.DictReader(open(REPO / "data" / "question_ids" / name)))
        assert len(rows) == n
        assert [int(r["position"]) for r in rows] == list(range(n))
        assert len({r["dataset_id"] for r in rows}) == n and len({r["run_id"] for r in rows}) == n


def test_read_csv_falls_back_to_gz(tmp_path):
    with gzip.open(tmp_path / "x.csv.gz", "wt", newline="") as f:
        f.write("id,v\na,1\n")
    assert read_csv(tmp_path / "x.csv") == [{"id": "a", "v": "1"}]
