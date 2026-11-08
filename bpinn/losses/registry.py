from bpinn.registry import Registry

LOSSES = Registry("loss")

# Terms that compute their own gradient (e.g. in chunks): name -> fn(model, batch, cfg, weight)
# that accumulates the gradient of weight * term into .grad and returns the unweighted value, with
# fn.active(batch) telling whether it applies to this batch (else the term is an ordinary loss).
TWO_PASS = Registry("two-pass loss")
