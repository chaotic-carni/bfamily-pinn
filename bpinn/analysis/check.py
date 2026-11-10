r"""Mechanical PASS/FAIL of an experiment's predictions against its result CSVs: the sweep's
`check` step. Writes RESULTS.md: a summary table, one section per prediction (data table,
threshold, values, verdict), report tables without a threshold (if any: {title, data, [columns],
[formats]}), the plots, and the run folders used. No prose.

A prediction is {id, statement, data, rule, [show], [formats], [expect_rows], [report]}:
- `data`: a data spec (load_data) giving one table;
- `rule`: {name: <RULES entry>, ...params}; verdict PASS, FAIL, or MISSING (no rows to judge,
  or a row count other than `expect_rows`);
- `show`: columns of the data table to print (default all; [] prints none); `formats`:
  {column: format spec}, also used for the rule's values (default ".6g");
- `report`: extra values printed without threshold: [{label, data, column, [agg], [format]}].

Data spec, applied in this order: `csv` (a file in results/) or `concat` (list of data specs);
`merge` {csv, by, columns} (add those columns of another file, matched on column `by`, e.g. a
measure's `group` onto its long table); `query` (pandas query, python engine); `rename` {old: new}; `assign` {column: constant};
`extract` {new: [column, regex]} (first regex group, numeric where possible); `derive`
{new: expression} (DataFrame.eval, in order); `groupby` (column or list) with `agg`
{new: [fn, column]} (fn: mean, min, max, median, sum, count, first; an optional third element is a
query applied inside each group first), or {new: [argmin|argmax, column, key]} (the key value at
the minimum / maximum); `post` {new: expression} after aggregation; `sort` (column or list,
ascending); `columns` (keep only these, in this order).

Rules (RULES registry), each over the prediction's data table; `where` (a query) restricts the rows
a rule looks at:
- `all_lt` / `all_gt` {column, threshold}: every row's value below / above the threshold. The
  threshold is a number or an aggregate of rows {agg: mean|min|max|median, column, where}.
- `all_ge` / `all_le` {column, threshold}: the same with $\geq$ / $\leq$.
- `corr_ge` {x, y, threshold, [method: spearman|pearson], [where]}: the correlation of columns x
  and y over the rows (Spearman rank correlation by default) $\geq$ threshold.
- `mean_ratio_ge` {column, a, b, k}: mean over the rows of query a $\geq$ k $\times$ mean over b.
- `monotone` {column, key, direction: increasing|decreasing, [order: ascending|descending],
  [average], [key_range], [per]}: strictly monotone over the key taken in `order`; average: mean
  over rows with the same key first (e.g. over seeds); key_range [lo, hi] keeps those keys; per:
  checked separately for each value of that column.
- `within_range_of` {column, a, b, margin}: values of a inside [min(b) - lo, max(b) + hi],
  margin = number or [lo, hi].
- `argmin_within` {value, key, interval, [per]}: the key value at the minimum of `value` lies in
  [lo, hi], for each value of `per`.
- `equal_to_decimals` {column, a, b, decimals}: the single rows of a and b are equal when rounded.
- `all_of` / `any_of` {rules: [...], [per_row]}: all / any of the sub-rules pass; with
  per_row: true the row-wise sub-rules (all_lt, all_gt) are combined row by row and every row
  must pass.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from bpinn.registry import Registry  # noqa: E402

RULES = Registry("rule")
DEFAULT_FORMAT = ".6g"


# ---------------------------------------------------------------- data

def _agg(group, fn, column, extra=None):
    if fn in ("argmin", "argmax"):
        idx = group[column].idxmin() if fn == "argmin" else group[column].idxmax()
        return group.loc[idx, extra]
    if extra is not None:
        group = group.query(extra, engine="python")
    s = group[column]
    if fn == "first":
        return s.iloc[0] if len(s) else np.nan
    if fn == "count":
        return int(s.count())
    return getattr(s, fn)()


def load_data(spec, results):
    """One DataFrame from a data spec (see the module docstring); results: the results folder."""
    if "concat" in spec:
        df = pd.concat([load_data(s, results) for s in spec["concat"]], ignore_index=True)
    else:
        df = pd.read_csv(Path(results) / spec["csv"])
    if "merge" in spec:
        m = spec["merge"]
        other = pd.read_csv(Path(results) / m["csv"])[[m["by"], *m["columns"]]]
        df = df.merge(other, on=m["by"], how="left", sort=False)
    if "query" in spec:
        df = df.query(spec["query"], engine="python")
    if "rename" in spec:
        df = df.rename(columns=spec["rename"])
    for col, value in (spec.get("assign") or {}).items():
        df = df.assign(**{col: value})
    for col, (src, regex) in (spec.get("extract") or {}).items():
        values = df[src].astype(str).str.extract(regex, expand=False)
        try:
            values = pd.to_numeric(values)
        except ValueError:
            pass
        df = df.assign(**{col: values})
    for col, expr in (spec.get("derive") or {}).items():
        df = df.assign(**{col: df.eval(expr)})
    if "groupby" in spec:
        keys = [spec["groupby"]] if isinstance(spec["groupby"], str) else list(spec["groupby"])
        rows = []
        for key, g in df.groupby(spec["groupby"], sort=True):
            key = key if isinstance(key, tuple) else (key,)
            row = dict(zip(keys, key))
            for col, how in spec["agg"].items():
                row[col] = _agg(g, *how)
            rows.append(row)
        df = pd.DataFrame(rows, columns=[*keys, *spec["agg"]])
    for col, expr in (spec.get("post") or {}).items():
        df = df.assign(**{col: df.eval(expr)})
    if "sort" in spec:
        df = df.sort_values(spec["sort"], kind="stable")
    if "columns" in spec:
        df = df[spec["columns"]]
    return df.reset_index(drop=True)


# ---------------------------------------------------------------- formatting

def fmt(v, spec=DEFAULT_FORMAT):
    if v is None or (isinstance(v, (float, np.floating)) and np.isnan(v)):
        return "n/a"
    if isinstance(v, (bool, np.bool_)):
        return "yes" if v else "no"
    if isinstance(v, str):
        return v
    if isinstance(v, (int, np.integer)) and spec == DEFAULT_FORMAT:
        return str(v)
    return format(v, spec)


def table(header, rows):
    lines = ["| " + " | ".join(str(h) for h in header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(v) for v in row) + " |" for row in rows]
    return "\n".join(lines)


def frame_table(df, formats, columns=None, extra=None):
    """Markdown table of df[columns] with per-column formats; extra: {header: Series} appended."""
    columns = list(df.columns) if columns is None else list(columns)
    extra = extra or {}
    rows = []
    for i in df.index:
        cells = [fmt(df.at[i, c], formats.get(c, DEFAULT_FORMAT)) for c in columns]
        cells += [fmt(s.get(i)) if i in s.index else "" for s in extra.values()]
        rows.append(cells)
    return table(columns + list(extra), rows)


# ---------------------------------------------------------------- rules
# each rule: fn(df, formats, **params) -> (ok: True/False/None, row_ok: Series or None, lines)

def _rows(df, where):
    return df.query(where, engine="python") if where else df


def _threshold(df, threshold, formats, column):
    if not isinstance(threshold, dict):
        return threshold, f"{threshold:g}"
    d = _rows(df, threshold.get("where"))
    col = threshold["column"]
    value = getattr(d[col], threshold["agg"])()
    where = f" where `{threshold['where']}`" if threshold.get("where") else ""
    return value, (f"{threshold['agg']} of `{col}`{where} = "
                   f"{fmt(value, formats.get(col, DEFAULT_FORMAT))} (n={len(d)})")


def _compare_all(df, formats, column, threshold, op, sign, where=None):
    d = _rows(df, where)
    thr, text = _threshold(df, threshold, formats, column)
    row_ok = op(d[column], thr)
    scope = f" with `{where}`" if where else ""
    lines = [f"threshold: `{column}` {sign} {text} for every row{scope}"]
    return (bool(row_ok.all()) if len(d) else None), row_ok, lines


@RULES.register("all_lt")
def all_lt(df, formats, column, threshold, where=None):
    return _compare_all(df, formats, column, threshold, lambda a, b: a < b, "<", where)


@RULES.register("all_gt")
def all_gt(df, formats, column, threshold, where=None):
    return _compare_all(df, formats, column, threshold, lambda a, b: a > b, ">", where)


@RULES.register("all_ge")
def all_ge(df, formats, column, threshold, where=None):
    return _compare_all(df, formats, column, threshold, lambda a, b: a >= b, "$\\geq$", where)


@RULES.register("all_le")
def all_le(df, formats, column, threshold, where=None):
    return _compare_all(df, formats, column, threshold, lambda a, b: a <= b, "$\\leq$", where)


@RULES.register("corr_ge")
def corr_ge(df, formats, x, y, threshold, method="spearman", where=None):
    d = _rows(df, where)[[x, y]].dropna()
    rho = d[x].corr(d[y], method=method) if len(d) > 1 else np.nan
    lines = [f"threshold: {method} correlation of `{x}` and `{y}` $\\geq$ {threshold:g}",
             f"correlation {fmt(rho, '.4f')} (n={len(d)})"]
    return (None if np.isnan(rho) else bool(rho >= threshold)), None, lines


@RULES.register("mean_ratio_ge")
def mean_ratio_ge(df, formats, column, a, b, k=1.0):
    da, db = _rows(df, a), _rows(df, b)
    f = formats.get(column, DEFAULT_FORMAT)
    ma, mb = da[column].mean(), db[column].mean()
    ratio = ma / mb if len(db) else np.nan
    lines = [f"threshold: mean of `{column}` over `{a}` $\\geq$ {k:g} $\\times$ mean over `{b}`",
             f"mean over `{a}`: {fmt(ma, f)} (n={len(da)}); mean over `{b}`: {fmt(mb, f)} "
             f"(n={len(db)}); ratio {fmt(ratio, f)}"]
    ok = None if not (len(da) and len(db)) else bool(ma >= k * mb)
    return ok, None, lines


def _strict(values, direction):
    pairs = list(zip(values, values[1:]))
    return all(b > a for a, b in pairs) if direction == "increasing" else all(b < a for a, b in pairs)


@RULES.register("monotone")
def monotone(df, formats, column, key, direction, order="ascending", average=False,
             key_range=None, per=None, where=None):
    d = _rows(df, where)
    if key_range is not None:
        d = d[(d[key] >= key_range[0]) & (d[key] <= key_range[1])]
    f, fk = formats.get(column, DEFAULT_FORMAT), formats.get(key, DEFAULT_FORMAT)
    groups = d.groupby(per, sort=True) if per else [(None, d)]
    oks, rows = [], []
    for p, g in groups:
        if average:
            s = g.groupby(key, sort=True)[column].agg(["mean", "count"])
            series = [(k, r["mean"], int(r["count"])) for k, r in s.iterrows()]
        else:
            g = g.sort_values(key, kind="stable")
            series = [(k, v, 1) for k, v in zip(g[key], g[column])]
        if order == "descending":
            series = series[::-1]
        oks.append(len(series) > 1 and _strict([v for _, v, _ in series], direction))
        for k, v, n in series:
            rows.append(([fmt(p[0] if isinstance(p, tuple) else p)] if per else [])
                        + [fmt(k, fk)] + ([n] if average else []) + [fmt(v, f)])
    header = ([per] if per else []) + [key] + (["n"] if average else []) + \
        [f"mean {column}" if average else column]
    rng = f", keys in [{key_range[0]:g}, {key_range[1]:g}]" if key_range is not None else ""
    lines = [f"threshold: `{column}` strictly {direction} over `{key}` taken {order}{rng}"
             + (f", for each `{per}`" if per else "") + (" (means over equal keys)" if average else ""),
             table(header, rows)]
    return (all(oks) if oks else None), None, lines


@RULES.register("within_range_of")
def within_range_of(df, formats, column, a, b, margin):
    lo_m, hi_m = (margin, margin) if not isinstance(margin, (list, tuple)) else margin
    da, db = _rows(df, a), _rows(df, b)
    f = formats.get(column, DEFAULT_FORMAT)
    if not (len(da) and len(db)):
        return None, None, [f"threshold: `{column}` of `{a}` inside [min − {lo_m:g}, max + {hi_m:g}] of `{b}`"]
    lo, hi = db[column].min() - lo_m, db[column].max() + hi_m
    row_ok = (da[column] >= lo) & (da[column] <= hi)
    lines = [f"threshold: `{column}` of `{a}` inside [min − {lo_m:g}, max + {hi_m:g}] of `{b}`",
             f"interval [{fmt(lo, f)}, {fmt(hi, f)}]"]
    return bool(row_ok.all()), row_ok, lines


@RULES.register("argmin_within")
def argmin_within(df, formats, value, key, interval, per=None, where=None):
    d = _rows(df, where)
    lo, hi = interval
    groups = d.groupby(per, sort=True) if per else [(None, d)]
    oks, rows = [], []
    for p, g in groups:
        g = g.sort_values(key, kind="stable")
        i = g[value].idxmin()
        k, v = g.at[i, key], g.at[i, value]
        oks.append(bool(lo <= k <= hi))
        rows.append(([fmt(p[0] if isinstance(p, tuple) else p, formats.get(per, DEFAULT_FORMAT))] if per else [])
                    + [fmt(k, formats.get(key, DEFAULT_FORMAT)), fmt(v, formats.get(value, DEFAULT_FORMAT)),
                       "yes" if oks[-1] else "no"])
    lines = [f"threshold: $\\arg\\min$ over `{key}` of `{value}` in [{lo:g}, {hi:g}]"
             + (f" for every `{per}`" if per else ""),
             table(([per] if per else []) + [f"argmin {key}", f"min {value}", "within"], rows)]
    return (all(oks) if oks else None), None, lines


@RULES.register("equal_to_decimals")
def equal_to_decimals(df, formats, column, a, b, decimals):
    da, db = _rows(df, a), _rows(df, b)
    lines = [f"threshold: `{column}` of `{a}` and of `{b}` equal to {decimals} decimal places"]
    if len(da) != 1 or len(db) != 1:
        return None, None, lines + [f"needs one row each, found {len(da)} and {len(db)}"]
    va, vb = da[column].iloc[0], db[column].iloc[0]
    f = formats.get(column, DEFAULT_FORMAT)
    lines.append(table(["rows", column, "rounded"],
                       [[a, fmt(va, f), fmt(round(va, decimals), f".{decimals}f")],
                        [b, fmt(vb, f), fmt(round(vb, decimals), f".{decimals}f")]]))
    return bool(round(va, decimals) == round(vb, decimals)), None, lines


def _combine(df, formats, rules, per_row, any_):
    results = [evaluate_rule(df, formats, r) for r in rules]
    lines = []
    for r, (ok, _, sub) in zip(rules, results):
        lines += [f"- `{r['name']}`: {verdict(ok)}; " + sub[0].removeprefix("threshold: ")] + sub[1:]
    if per_row:
        if any(row_ok is None for _, row_ok, _ in results):
            raise ValueError("per_row needs row-wise sub-rules (all_lt, all_gt)")
        frame = pd.concat([row_ok for _, row_ok, _ in results], axis=1).fillna(False).astype(bool)
        row_ok = frame.any(axis=1) if any_ else frame.all(axis=1)
        return (bool(row_ok.all()) if len(row_ok) else None), row_ok, lines
    oks = [ok for ok, _, _ in results]
    if any(ok is None for ok in oks):
        return None, None, lines
    return (any(oks) if any_ else all(oks)), None, lines


@RULES.register("all_of")
def all_of(df, formats, rules, per_row=False):
    ok, row_ok, lines = _combine(df, formats, rules, per_row, any_=False)
    return ok, row_ok, [("every row meets all of:" if per_row else "all of:")] + lines


@RULES.register("any_of")
def any_of(df, formats, rules, per_row=False):
    ok, row_ok, lines = _combine(df, formats, rules, per_row, any_=True)
    return ok, row_ok, [("every row meets at least one of:" if per_row else "at least one of:")] + lines


def evaluate_rule(df, formats, rule):
    rule = dict(rule)
    return RULES.get(rule.pop("name"))(df, formats, **rule)


def verdict(ok):
    return "MISSING" if ok is None else ("PASS" if ok else "FAIL")


# ---------------------------------------------------------------- predictions

def evaluate(pred, results):
    """(verdict, markdown section) of one prediction."""
    formats = pred.get("formats") or {}
    head = f"### {pred['id']}: {pred['statement']}"
    try:
        df = load_data(pred["data"], results)
    except FileNotFoundError as err:
        return "MISSING", f"{head}\n\ndata missing: `{Path(err.filename).name}`\n\n**MISSING**"
    ok, row_ok, lines = evaluate_rule(df, formats, pred["rule"])
    expect = pred.get("expect_rows")
    if expect is not None and len(df) != expect:
        ok = None
        lines.append(f"rows: {len(df)}, expected {expect}")
    v = verdict(ok)
    parts = [head]
    show = pred.get("show")
    if show is None or len(show):
        extra = {"met": row_ok} if row_ok is not None else None
        parts.append(frame_table(df, formats, show, extra))
    parts.append("\n\n".join(lines))
    for r in pred.get("report") or []:
        d = load_data(r["data"], results)
        value = _agg(d, r.get("agg", "first"), r["column"]) if len(d) else np.nan
        parts.append(f"{r['label']}: {fmt(value, r.get('format', DEFAULT_FORMAT))}")
    parts.append(f"**{v}**")
    return v, "\n\n".join(parts)


# ---------------------------------------------------------------- plots

def plot(spec, results):
    """One figure from a plot spec: {out, data, x, y (column or list), [kind: line|scatter],
    [group] (one series per value), [panels] (one panel per value of a column) or
    [y_panels: true] (one panel per y column), [logy] (true or list of y columns),
    [hline] (number, or {y column: value}), [diag] (y = x line), [ref] ({y column: reference
    column}: the reference column drawn once per panel, dashed black), [title]}."""
    df = load_data(spec["data"], results)
    ys = [spec["y"]] if isinstance(spec["y"], str) else list(spec["y"])
    if spec.get("panels"):
        panels = [(f"{spec['panels']} = {v:g}" if isinstance(v, (int, float)) else f"{spec['panels']} = {v}",
                   df[df[spec["panels"]] == v], ys) for v in df[spec["panels"]].drop_duplicates()]
    elif spec.get("y_panels"):
        panels = [("", df, [y]) for y in ys]
    else:
        panels = [("", df, ys)]
    fig, axes = plt.subplots(1, len(panels), figsize=(4.2 * len(panels), 3.4), squeeze=False)
    logy = spec.get("logy", False)
    for ax, (title, d, cols) in zip(axes[0], panels):
        groups = d.groupby(spec["group"], sort=False) if spec.get("group") else [(None, d)]
        for g, dg in groups:
            for y in cols:
                label = " ".join(str(s) for s in ((g[0] if isinstance(g, tuple) else g),
                                                  y if len(cols) > 1 else None) if s is not None)
                if spec.get("kind", "line") == "scatter":
                    ax.scatter(dg[spec["x"]], dg[y], s=14, label=label or None)
                else:
                    ax.plot(dg[spec["x"]], dg[y], lw=0.9, label=label or None)
        if logy is True or (isinstance(logy, list) and any(y in logy for y in cols)):
            ax.set_yscale("log")
        hline = spec.get("hline")
        for y in cols:
            value = hline.get(y) if isinstance(hline, dict) else hline
            if value is not None:
                ax.axhline(value, color="k", lw=0.8, ls=":")
        refs = [(spec.get("ref") or {}).get(y) for y in cols]
        r = d.drop_duplicates(spec["x"]).sort_values(spec["x"])
        for i, ref in enumerate(c for c in refs if c is not None):
            ax.plot(r[spec["x"]], r[ref], "k--", lw=0.9, label=None if i else "reference")
        if spec.get("diag"):
            lim = [min(d[spec["x"]].min(), d[cols].min().min()), max(d[spec["x"]].max(), d[cols].max().max())]
            ax.plot(lim, lim, "k:", lw=0.8)
        ax.set_xlabel(spec["x"])
        ax.set_ylabel(", ".join(cols))
        if title:
            ax.set_title(title)
        handles = ax.get_legend_handles_labels()[0]
        if 0 < len(handles) <= 12:
            ax.legend(fontsize=7)
    if spec.get("title"):
        fig.suptitle(spec["title"])
    fig.tight_layout()
    fig.savefig(Path(results) / spec["out"], dpi=150)
    plt.close(fig)
    return spec["out"]


# ---------------------------------------------------------------- RESULTS.md

def runs_used(results, sources):
    """'- `run_name`: `run`' for every (run_name, run) pair in the source CSVs, first seen first."""
    seen, lines = set(), []
    for name in sources:
        path = Path(results) / name
        if not path.exists():
            continue
        df = pd.read_csv(path)
        if not {"run_name", "run"} <= set(df.columns):
            continue
        for r in df[["run_name", "run"]].drop_duplicates().itertuples(index=False):
            if (r.run_name, r.run) not in seen:
                seen.add((r.run_name, r.run))
                lines.append(f"- `{r.run_name}`: `{r.run}`")
    return lines


def report_table(spec, results):
    """A table without a threshold: {title, data, [columns], [formats]}."""
    try:
        df = load_data(spec["data"], results)
    except FileNotFoundError as err:
        return f"### {spec['title']}\n\ndata missing (`{Path(err.filename).name}`)"
    return f"### {spec['title']}\n\n" + frame_table(df, spec.get("formats") or {}, spec.get("columns"))


def check(title, predictions, results, plots=(), sources=(), tables=()):
    """Write results/RESULTS.md; returns {id: verdict}. tables: report tables without a
    threshold, in a "Tables" section after the predictions (left out when there are none)."""
    results = Path(results)
    verdicts, sections = {}, []
    for pred in predictions:
        v, text = evaluate(pred, results)
        verdicts[pred["id"]] = v
        sections.append(text)
    figs = []
    for spec in plots:
        try:
            figs.append(f"![{Path(spec['out']).stem}]({plot(spec, results)})")
        except FileNotFoundError as err:
            figs.append(f"plot `{spec['out']}`: data missing (`{Path(err.filename).name}`)")
    body = [f"# {title}", "", table(["id", "result"], [[k, v] for k, v in verdicts.items()]), "",
            "## Predictions", "", "\n\n".join(sections), ""]
    if tables:
        body += ["## Tables", "", "\n\n".join(report_table(t, results) for t in tables), ""]
    body += ["## Plots", "", "\n\n".join(figs), "",
            "## Run folders used", ""] + runs_used(results, sources)
    (results / "RESULTS.md").write_text("\n".join(body) + "\n")
    print("\n".join(f"{k}: {v}" for k, v in verdicts.items()))
    return verdicts
