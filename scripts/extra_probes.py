"""Wave two predictions, grouped by the capability under test."""

EXTRA_PROBES = [
    # Ownership and lifetimes
    ("11-probe", "Can a caller borrow a prefix of its own vector?", "pass"),
    ("12-probe", "Can a view of a local vector survive return?", "view_escapes"),
    ("13-probe", "Can a vector grow after its view's last read?", "pass"),
    ("14-probe", "Can a vector grow while a slice remains live?", "live_view"),
    ("15-probe", "Can a read parameter be used to append an element?", "cannot_mutate_immutable_borrow"),
    # Effects
    ("16-probe", "Does a fixed clock supply time zero?", "pass"),
    ("17-probe", "Can a needs row name a clock layer?", "effect_kind_mismatch"),
    ("18-probe", "Can a local catch recover an offset without exposing failure?", "pass"),
    ("19-probe", "Can an infallible function raise Malformed?", "unhandled_failure"),
    ("20-probe", "Does a helper inherit the caller's fixed clock?", "pass"),
    # Allocation
    ("21-probe", "Can a scalar read from arena storage survive teardown?", "pass"),
    ("22-probe", "Can slicing an arena allocation let it escape?", "region_escape_return"),
    ("23-probe", "Does an owned vector copy survive arena teardown?", "pass"),
    ("24-probe", "Can slice allocation proceed without an arena?", "service_wiring"),
    ("25-probe", "Can a vector element change without heap allocation?", "pass"),
    # Concurrency
    ("26-probe", "Does PoolTasks report positive parallelism?", "pass"),
    ("27-probe", "Can code query pool width without Tasks?", "service_wiring"),
    ("28-probe", "Does dynamic map process a partial final chunk in order?", "pass"),
    ("29-probe", "Does joining a scoped task return its value?", "pass"),
    ("30-probe", "Can a scope discard an unconsumed task handle?", "linear_not_consumed"),
]

# Expected diagnostic starts in src/probe.blood (one-based line and column).
LOCATIONS = {
    "12-probe": (5, 5),
    "14-probe": (5, 5),
    "15-probe": (4, 5),
    "17-probe": (3, 1),
    "19-probe": (4, 5),
    "22-probe": (4, 5),
    "24-probe": (4, 16),
    "27-probe": (4, 5),
    "30-probe": (5, 20),
}
