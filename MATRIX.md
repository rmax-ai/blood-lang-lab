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
