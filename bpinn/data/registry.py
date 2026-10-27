from bpinn.registry import Registry

CASES = Registry("case")

EVALUATORS = Registry("evaluator")

# case name -> builder (case_cfg, device) -> callback(model) -> dict of metrics, used by eval_every
TRACKERS = Registry("tracker")
