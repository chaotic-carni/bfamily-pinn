"""Prediction checks: each rule on hand-made tables (a PASS and a FAIL case), data transforms,
MISSING verdicts and the RESULTS.md layout."""

import pandas as pd
import pytest

from bpinn.analysis.check import check, evaluate, evaluate_rule, load_data, verdict


@pytest.fixture
def results(tmp_path):
    pd.DataFrame({
        "group": ["A", "A", "A", "B", "B", "B"],
        "seed": [0, 1, 2, 0, 1, 2],
        "lam": [1, 10, 100, 1, 10, 100],
        "x": [0.1, 0.2, 0.3, 1.0, 2.0, 3.0],
        "y": [3.0, 2.0, 1.0, 0.5, 0.6, 0.7],
        "run_name": ["a0", "a1", "a2", "b0", "b1", "b2"],
        "run": ["r/a0", "r/a1", "r/a2", "r/b0", "r/b1", "r/b2"],
    }).to_csv(tmp_path / "t.csv", index=False)
    return tmp_path


def run(results, rule, **data):
    df = load_data({"csv": "t.csv", **data}, results)
    return verdict(evaluate_rule(df, {}, rule)[0])


def test_all_lt_and_all_gt(results):
    assert run(results, {"name": "all_lt", "column": "x", "threshold": 0.5}, query='group == "A"') == "PASS"
    assert run(results, {"name": "all_lt", "column": "x", "threshold": 0.25}, query='group == "A"') == "FAIL"
    assert run(results, {"name": "all_gt", "column": "x", "threshold": 0.5, "where": 'group == "B"'}) == "PASS"
    assert run(results, {"name": "all_gt", "column": "x", "threshold": 0.5}) == "FAIL"
    # threshold as an aggregate of other rows: every A below the mean of B
    thr = {"agg": "mean", "column": "x", "where": 'group == "B"'}
    assert run(results, {"name": "all_lt", "column": "x", "threshold": thr, "where": 'group == "A"'}) == "PASS"
    assert run(results, {"name": "all_gt", "column": "x", "threshold": thr, "where": 'group == "A"'}) == "FAIL"
    assert run(results, {"name": "all_lt", "column": "x", "threshold": 1, "where": 'group == "C"'}) == "MISSING"


def test_all_ge_all_le_and_corr_ge(results):
    assert run(results, {"name": "all_ge", "column": "x", "threshold": 1.0}, query='group == "B"') == "PASS"
    assert run(results, {"name": "all_gt", "column": "x", "threshold": 1.0}, query='group == "B"') == "FAIL"
    assert run(results, {"name": "all_le", "column": "x", "threshold": 0.3}, query='group == "A"') == "PASS"
    assert run(results, {"name": "all_le", "column": "x", "threshold": 0.29}, query='group == "A"') == "FAIL"
    # A: x up, y down (rank correlation -1); B: both up (+1); all six: x and y ranks
    assert run(results, {"name": "corr_ge", "x": "x", "y": "y", "threshold": 0.99, "where": 'group == "B"'}) == "PASS"
    assert run(results, {"name": "corr_ge", "x": "x", "y": "y", "threshold": -0.99, "where": 'group == "A"'}) == "FAIL"
    df = load_data({"csv": "t.csv"}, results)
    ok, _, lines = evaluate_rule(df, {}, {"name": "corr_ge", "x": "x", "y": "y", "threshold": 0})
    assert ok is False and f"{df.x.corr(df.y, method='spearman'):.4f}" in lines[1]
    assert evaluate_rule(df, {}, {"name": "corr_ge", "x": "x", "y": "y", "threshold": 0, "method": "pearson"})[0] \
        == bool(df.x.corr(df.y) >= 0)
    assert run(results, {"name": "corr_ge", "x": "x", "y": "y", "threshold": 0, "where": 'group == "C"'}) == "MISSING"


def test_mean_ratio_ge(results):
    rule = {"name": "mean_ratio_ge", "column": "x", "a": 'group == "B"', "b": 'group == "A"'}
    assert run(results, {**rule, "k": 9.9}) == "PASS"         # 2.0 >= 9.9 * 0.2
    assert run(results, {**rule, "k": 10.5}) == "FAIL"


def test_monotone(results):
    rule = {"name": "monotone", "column": "x", "key": "lam"}
    assert run(results, {**rule, "direction": "increasing", "per": "group"}) == "PASS"
    assert run(results, {**rule, "direction": "decreasing", "per": "group"}) == "FAIL"
    # averaging over equal keys: y means 1.75, 1.3, 0.85 decrease
    assert run(results, {**rule, "column": "y", "direction": "decreasing", "average": True}) == "PASS"
    # per group B, y increases; with key order descending it decreases
    assert run(results, {**rule, "column": "y", "direction": "decreasing", "order": "descending",
                         "where": 'group == "B"'}) == "PASS"
    assert run(results, {**rule, "column": "y", "direction": "decreasing", "where": 'group == "B"'}) == "FAIL"
    # key range keeps only lam in [1, 10]
    assert run(results, {**rule, "column": "y", "direction": "increasing", "where": 'group == "B"',
                         "key_range": [1, 10]}) == "PASS"


def test_within_range_of(results):
    rule = {"name": "within_range_of", "column": "y", "a": 'group == "B"', "b": 'group == "A"'}
    assert run(results, {**rule, "margin": 0.0}) == "FAIL"          # 0.5 < min(A) = 1
    assert run(results, {**rule, "margin": [0.5, 0.0]}) == "PASS"   # [0.5, 3]


def test_argmin_within(results):
    rule = {"name": "argmin_within", "value": "y", "key": "lam", "per": "group"}
    assert run(results, {**rule, "interval": [1, 100]}) == "PASS"   # A: 100, B: 1
    assert run(results, {**rule, "interval": [50, 200]}) == "FAIL"


def test_equal_to_decimals(results):
    rule = {"name": "equal_to_decimals", "column": "x", "a": 'run_name == "a0"', "b": 'run_name == "a1"'}
    assert run(results, {**rule, "decimals": 0}) == "PASS"          # 0.1 and 0.2 round to 0
    assert run(results, {**rule, "decimals": 1}) == "FAIL"
    assert run(results, {**rule, "decimals": 1, "a": 'group == "A"'}) == "MISSING"


def test_all_of_and_any_of(results):
    lt = {"name": "all_lt", "column": "x", "threshold": 0.25}
    gt = {"name": "all_gt", "column": "y", "threshold": 1.5}
    a = {"query": 'group == "A"'}
    # a0: x < 0.25 and y > 1.5; a1: both; a2: neither by x, y = 1.0 fails too
    assert run(results, {"name": "all_of", "rules": [lt, gt]}, **a) == "FAIL"
    assert run(results, {"name": "any_of", "rules": [lt, gt]}, **a) == "FAIL"
    assert run(results, {"name": "any_of", "rules": [lt, {**gt, "threshold": 0.5}]}, **a) == "PASS"
    assert run(results, {"name": "all_of", "rules": [{**lt, "threshold": 1}, {**gt, "threshold": 0.5}]}, **a) == "PASS"
    # row by row: (x < 0.15) or (y < 2.5) holds for every row, though neither holds for all rows
    rules = [{"name": "all_lt", "column": "x", "threshold": 0.15},
             {"name": "all_lt", "column": "y", "threshold": 2.5}]
    assert run(results, {"name": "any_of", "rules": rules}, **a) == "FAIL"
    assert run(results, {"name": "any_of", "rules": rules, "per_row": True}, **a) == "PASS"
    assert run(results, {"name": "all_of", "rules": rules, "per_row": True}, **a) == "FAIL"


def test_data_transforms(results, tmp_path):
    df = load_data({"csv": "t.csv", "derive": {"z": "x * 2"}, "groupby": "group",
                    "agg": {"x1": ["first", "x", "lam == 10"], "y_min": ["min", "y"],
                            "lam_at_min": ["argmin", "y", "lam"], "n": ["count", "x"]},
                    "post": {"r": "x1 / y_min"}}, results)
    assert df.group.tolist() == ["A", "B"]
    assert df.x1.tolist() == [0.2, 2.0] and df.lam_at_min.tolist() == [100, 1] and df.n.tolist() == [3, 3]
    assert df.r.tolist() == pytest.approx([0.2, 4.0])
    pd.DataFrame({"label": ["ic10 s0", "ic100 s1"], "v": [1, 2]}).to_csv(tmp_path / "l.csv", index=False)
    df = load_data({"concat": [{"csv": "l.csv", "extract": {"lam": ["label", r"ic(\d+) "]}},
                               {"csv": "t.csv", "query": "seed == 0", "rename": {"x": "v"},
                                "assign": {"lam": 0}, "columns": ["v", "lam"]}],
                    "sort": "lam", "columns": ["lam", "v"]}, tmp_path)
    assert df.lam.tolist() == [0, 0, 10, 100] and df.v.tolist() == [0.1, 1.0, 1, 2]


def test_expected_rows_and_missing_data(results):
    pred = {"id": "P", "statement": "s", "data": {"csv": "t.csv"}, "expect_rows": 5,
            "rule": {"name": "all_lt", "column": "x", "threshold": 10}}
    assert evaluate(pred, results)[0] == "MISSING"
    assert evaluate({**pred, "expect_rows": 6}, results)[0] == "PASS"
    assert evaluate({**pred, "data": {"csv": "absent.csv"}}, results)[0] == "MISSING"


def test_results_md_layout(results):
    preds = [{"id": "P1", "statement": "x small", "data": {"csv": "t.csv", "query": 'group == "A"'},
              "show": ["run_name", "x"], "formats": {"x": ".3f"},
              "rule": {"name": "all_lt", "column": "x", "threshold": 0.5},
              "report": [{"label": "max y", "data": {"csv": "t.csv"}, "column": "y", "agg": "max",
                          "format": ".2f"}]},
             {"id": "P2", "statement": "x large", "data": {"csv": "t.csv"},
              "rule": {"name": "all_gt", "column": "x", "threshold": 0.5}}]
    plots = [{"out": "p.png", "data": {"csv": "t.csv"}, "x": "lam", "y": ["x", "y"], "panels": "group",
              "logy": True}]
    verdicts = check("T results", preds, results, plots, sources=["t.csv"])
    assert verdicts == {"P1": "PASS", "P2": "FAIL"}
    text = (results / "RESULTS.md").read_text()
    heads = [line for line in text.splitlines() if line.startswith("#")]
    assert heads == ["# T results", "## Predictions", "### P1: x small", "### P2: x large",
                     "## Plots", "## Run folders used"]
    assert "| P1 | PASS |" in text and "| a2 | 0.300 | yes |" in text and "max y: 3.00" in text
    assert "- `b2`: `r/b2`" in text and (results / "p.png").exists()


def test_plot_draws_the_reference_once_per_panel(tmp_path, monkeypatch):
    import bpinn.analysis.check as chk
    t = [0.0, 1.0, 2.0]
    pd.DataFrame({"run_name": ["a"] * 3 + ["b"] * 3, "g": ["A"] * 3 + ["B"] * 3, "t": t * 2,
                  "q": [0, 1.1, 2.1, 0, 0.9, 1.8], "q_ref": t * 2}).to_csv(tmp_path / "c.csv", index=False)
    figs = []
    monkeypatch.setattr(chk.plt, "close", figs.append)
    chk.plot({"out": "c.png", "data": {"csv": "c.csv"}, "x": "t", "y": "q", "group": "run_name",
              "panels": "g", "ref": {"q": "q_ref"}}, tmp_path)
    for ax in figs[0].axes:
        lines = [ln for ln in ax.get_lines() if ln.get_label() == "reference"]
        assert len(ax.get_lines()) == 2 and len(lines) == 1
        assert list(lines[0].get_xdata()) == t and list(lines[0].get_ydata()) == t
    assert (tmp_path / "c.png").exists()


def test_report_tables_section(results):
    tables = [{"title": "all rows", "data": {"csv": "t.csv", "query": 'group == "A"'}, "columns": ["run_name", "x"],
               "formats": {"x": ".3f"}},
              {"title": "absent", "data": {"csv": "absent.csv"}}]
    check("T results", [], results, tables=tables)
    text = (results / "RESULTS.md").read_text()
    heads = [line for line in text.splitlines() if line.startswith("#")]
    assert heads == ["# T results", "## Predictions", "## Tables", "### all rows", "### absent", "## Plots",
                     "## Run folders used"]
    assert "| run_name | x |" in text and "| a2 | 0.300 |" in text and "data missing (`absent.csv`)" in text
    check("T results", [], results)
    assert "## Tables" not in (results / "RESULTS.md").read_text()


def test_grouping_no_rows_gives_missing(results):
    data = {"csv": "t.csv", "query": 'group == "C"', "groupby": "group",
            "agg": {"hi": ["max", "x"], "lo": ["min", "x"]}, "post": {"spread": "hi - lo"}}
    df = load_data(data, results)
    assert len(df) == 0 and list(df.columns) == ["group", "hi", "lo", "spread"]
    pred = {"id": "P", "statement": "s", "data": data, "expect_rows": 1,
            "rule": {"name": "all_gt", "column": "spread", "threshold": 0.1}}
    assert evaluate(pred, results)[0] == "MISSING"


def test_merge_adds_columns_by_key(results):
    pd.DataFrame({"run_name": ["b0", "a1", "b0", "zz"], "t": [0, 0, 1, 0]}).to_csv(results / "long.csv", index=False)
    df = load_data({"csv": "long.csv", "merge": {"csv": "t.csv", "by": "run_name", "columns": ["group", "seed"]},
                    "query": 'group == "B"'}, results)
    assert df.run_name.tolist() == ["b0", "b0"] and df.t.tolist() == [0, 1] and df.seed.tolist() == [0, 0]
    df = load_data({"csv": "long.csv", "merge": {"csv": "t.csv", "by": "run_name", "columns": ["group"]}}, results)
    assert df.group.tolist()[:3] == ["B", "A", "B"] and pd.isna(df.group[3])
