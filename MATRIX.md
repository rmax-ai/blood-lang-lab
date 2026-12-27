# Capability matrix

Darwin arm64 · blood 0.0.24 (store vintage #e480e909) · moon 2.6.9 · Apple clang version 16.0.0 (clang-1600.0.26.6)

| id | question | expected | observed | verdict |
| --- | --- | --- | --- | --- |
| 01-linear | Can a linear ticket go unused? | linear_not_consumed | linear_not_consumed | Rejected by design |
| 02-move | Can a caller read a moved vector? | use_after_move | use_after_move | Rejected by design |
| 03-effects | Can a function write without a Stdio provider? | service_wiring | service_wiring | Rejected by design |
| 04-failure | Does propagation preserve the error offset? | pass | pass | Supported |
| 05-arena | Can a slice escape its arena? | region_escape_return | region_escape_return | Rejected by design |
| 06-budget | Can a borrowed sum run with a zero heap budget? | pass | pass | Supported |
| 07-utf8 | Does decoding reject a truncated scalar? | pass | pass | Supported |
| 08-parallel | Does pool map match sequential order? | pass | pass | Supported |
| 09-visibility | Is a private function hidden across namespaces? | unbound_name | unbound_name | Rejected by design |
| 10-diagnostic | Does returning text as u64 identify the expression? | type_mismatch | type_mismatch | Rejected by design |
| 11-probe | Can a caller borrow a prefix of its own vector? | pass | pass | Supported |
| 12-probe | Can a view of a local vector survive return? | view_escapes | view_escapes | Rejected by design |
| 13-probe | Can a vector grow after its view's last read? | pass | pass | Supported |
| 14-probe | Can a vector grow while a slice remains live? | live_view | live_view | Rejected by design |
| 15-probe | Can a read parameter be used to append an element? | cannot_mutate_immutable_borrow | cannot_mutate_immutable_borrow | Rejected by design |
| 16-probe | Does a fixed clock supply time zero? | pass | pass | Supported |
| 17-probe | Can a needs row name a clock layer? | effect_kind_mismatch | effect_kind_mismatch | Rejected by design |
| 18-probe | Can a local catch recover an offset without exposing failure? | pass | pass | Supported |
| 19-probe | Can an infallible function raise Malformed? | unhandled_failure | unhandled_failure | Rejected by design |
| 20-probe | Does a helper inherit the caller's fixed clock? | pass | pass | Supported |
| 21-probe | Can a scalar read from arena storage survive teardown? | pass | pass | Supported |
| 22-probe | Can slicing an arena allocation let it escape? | region_escape_return | region_escape_return | Rejected by design |
| 23-probe | Does an owned vector copy survive arena teardown? | pass | pass | Supported |
| 24-probe | Can slice allocation proceed without an arena? | service_wiring | service_wiring | Rejected by design |
| 25-probe | Can a vector element change without heap allocation? | pass | pass | Supported |
| 26-probe | Does PoolTasks report positive parallelism? | pass | pass | Supported |
| 27-probe | Can code query pool width without Tasks? | service_wiring | service_wiring | Rejected by design |
| 28-probe | Does dynamic map process a partial final chunk in order? | pass | pass | Supported |
| 29-probe | Does joining a scoped task return its value? | pass | pass | Supported |
| 30-probe | Can a scope discard an unconsumed task handle? | linear_not_consumed | linear_not_consumed | Rejected by design |
