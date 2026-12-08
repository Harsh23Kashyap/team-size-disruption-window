import json
import os
import sys
from datetime import date

import numpy as np
import pandas as pd
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import disruption as m  # noqa: E402
import run_extension as ext  # noqa: E402


def test_team_size():
    assert m.team_size("G.K.Savvidy and K.G.Savvidy") == 2
    assert m.team_size("A. Smith (MIT, Cambridge), B. Jones, and C. Lee") == 3
    assert m.team_size("J. Doe") == 1


def test_id_date():
    assert m.id_date(9301001) == date(1993, 1, 1)
    assert m.id_date(1001) == date(2000, 1, 1)
    assert m.id_date(212345) == date(2002, 12, 1)


def test_disruption_toy():
    # focal 9401001 cites 9301001; 9501001 cites focal only (n_i); 9501002 cites focal and its reference (n_j);
    # 9501003 cites only the reference (n_k); 9201001 cites the reference but predates the focal paper
    edges = [(9401001, 9301001), (9501001, 9401001), (9501002, 9401001), (9501002, 9301001),
             (9501003, 9301001), (9201001, 9301001)]
    refs, citers = {}, {}
    for a, b in edges:
        refs.setdefault(a, set()).add(b)
        citers.setdefault(b, set()).add(a)
    dates = {p: m.id_date(p) for p in {x for e in edges for x in e}}
    d = m.disruption(9401001, 1995, dates, refs, citers)
    assert (d["n_i"], d["n_j"], d["n_k"]) == (1, 1, 1)
    assert d["D"] == 0
    assert np.isnan(m.disruption(9401001, 1994, dates, refs, citers)["D"])


def test_split_is_disjoint():
    ids = range(100)
    assert m.split_ids(ids, "dev").isdisjoint(m.split_ids(ids, "eval"))


def test_fit_recovers_slope():
    rng = np.random.default_rng(0)
    n = 400
    df = pd.DataFrame({"k": rng.integers(1, 8, n), "r": rng.integers(5, 40, n), "c": rng.integers(1, 50, n),
                       "year": rng.choice([1993, 1994], n)})
    df["D"] = -0.05 * np.log(df["k"]) + rng.normal(0, 0.01, n)
    assert m.fit_eq1(df)["b_k"] == pytest.approx(-0.05, abs=0.005)
    dup = pd.concat([df, df.iloc[:10]])
    assert m.fit_eq1(dup)["n"] == n + 10


def test_runner_refuses_broken_seal(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text("x")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"PROTOCOL.md": "0" * 64}}))
    with pytest.raises(SystemExit, match="seal broken"):
        ext.main(str(tmp_path))


def test_runner_refuses_overwrite(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {}}))
    (tmp_path / "results" / "extension.json").write_text("{}")
    with pytest.raises(FileExistsError):
        ext.main(str(tmp_path))
