"""Archives a run for a given reason"""

import argparse
import json
import shutil
from pathlib import Path

from omegaconf import OmegaConf

from bpinn.tracking.meta import now_iso


ARCHIVE = "_archive"


def _load_meta(run):
    """read meta.json in a run folder; {} if it doesn't exist"""
    if not run.exists():
        return {}
    with open(run) as f:
        return json.load(f)


def _save_meta(run, meta):
    """Write meta.json in a run folder"""
    text = json.dumps(meta, indent=2)
    with open(run, "w") as f:
        f.write(text)


def _tag_mlflow(run, archived):
    """Updates the tag of the mlflow as well based on users command"""
    path = run / "config.yaml"
    if not path.exists():
        return
    cfg = OmegaConf.load(path)
    if not cfg.get("tracking") or not cfg.tracking.get("mlflow"):
        return
    try:
        import mlflow

        mlflow.set_tracking_uri(cfg.tracking.uri)
        found = mlflow.search_runs(
            experiment_names=[cfg.family.name],
            filter_string=f"tags.run_folder ='{run.name}'",
        )
        for run_id in found["run_id"]:
            mlflow.MlflowClient().set_tag(run_id, "archived", str(archived).lower())
    except Exception as err:
        print(f"warning: could not tag MLflow run ({err})")


def archive(run_path, reason):
    """A function which archives a run at run_path and mentions the reason in the meta data file of the run"""
    run = Path(run_path).resolve()
    if not run.is_dir():
        raise SystemExit(f"{run} is not a valid folder")
    if run.parent.name == ARCHIVE:
        raise SystemExit("Cannot archive an archived run, no inceptions please")
    target = run.parent / ARCHIVE / run.name
    if target.exists():
        raise SystemExit(f"{run.name} Run Already exists in archive")
    target.parent.mkdir(exist_ok=True)
    shutil.move(str(run), str(target))
    meta_path = target / "meta.json"
    meta = _load_meta(meta_path)
    meta["archived"] = True
    meta["archive_reason"] = reason
    meta["archived_at"] = now_iso()
    _save_meta(meta_path, meta)
    _tag_mlflow(target, True)
    print(f"archived -> {target}")


def unarchive(run_path):
    """A function to unarchive an already archived run"""
    run = Path(run_path).resolve()
    if not run.is_dir():
        raise SystemExit(f"{run} is not a valid run folder")
    if run.parent.name != ARCHIVE:
        raise SystemExit(f"Folder not in Archive, location is {run}")
    target = run.parent.parent / run.name
    if target.exists():
        raise SystemExit(f"{run.name} Run already exist in {run.parent.parent}")
    shutil.move(str(run), str(target))
    meta_path = target / "meta.json"
    meta = _load_meta(meta_path)
    meta["archived"] = False
    meta["unarchived_at"] = now_iso()
    _save_meta(meta_path, meta)
    _tag_mlflow(target, False)
    print(f"restored -> {target}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("run", help="path to the run folder")
    parser.add_argument("--reason", help="why the run is being archived")
    parser.add_argument("--undo", action="store_true", help="move an archived run back")
    args = parser.parse_args()

    if not args.undo and not args.reason:
        parser.error("--reason is required when archiving")

    elif not args.undo:
        archive(args.run, args.reason)

    else:
        unarchive(args.run)


if __name__ == "__main__":
    main()
