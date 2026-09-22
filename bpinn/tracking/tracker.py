"""Thin MLflow adapter: mirrors a run folder into the MLFlow dahsboard
this is just a view of it and the run folder is the source of truth, everything
can be switched off (tracking.mlflow=false) without losing data"""

from pathlib import Path

import mlflow

_MLFLOW_STATUS = {
    "finished": "FINISHED",
    "failed": "FAILED",
    "interrupted": "KILLED",
}

def _flatten(value, prefix=""):
    """Turn nested dicts/lists into 1 flat dict """
    if isinstance(value, dict):
        items = value.items()
    elif isinstance(value, list):
        items = enumerate(value)
    else:
        return {prefix : value}
    flat = {}
    for key, sub in items:
        name = f"{prefix}.{key}" if prefix else str(key)
        flat.update(_flatten(sub,name))
    return flat

def start_run(cfg_dict, run_dir, tracking_uri):
    """Open an MLflow run in the experimnet named after the family; log the config"""
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment(cfg_dict["family"]["name"])
    mlflow.start_run(run_name=Path(run_dir).name)
    mlflow.log_params(_flatten(cfg_dict))
    mlflow.set_tags({"note": cfg_dict["note"], "run_folder": Path(run_dir).name})


def finish_run(history, final, run_dir, status):
    """Log the loss curves and final metrics, attach the run folder, close the run"""
    for row in history:
        numeric = {
            k: v for k, v in row.items() if k != "step" and isinstance(v, (int, float))
        }
        mlflow.log_metrics(numeric, step=row["step"])
    if final:
        mlflow.log_metrics({f"final.{k}": v for k, v in final.items()})
    mlflow.set_tag("status", status)
    mlflow.log_artifacts(str(run_dir))
    mlflow.end_run(status=_MLFLOW_STATUS.get(status, "FAILED"))
