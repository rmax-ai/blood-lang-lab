Keep experiments small and give each one a prediction in scripts/lab.py.
Use ./lab quickcheck during editing and ./lab verify before delivery.
Run ./lab report to refresh evidence and review matrix changes.
Preserve isolated stores and keep generated executables out of Git.
When changing the Blood pin, update both host profiles, checksums, locks,
doctor and documentation together. Report untested hosts explicitly.

Keep MATRIX.md and findings.json synchronized. Verify a second report produces
identical bytes on the same host. Keep evaluation fixtures synthetic and offline.
Run ./lab kv after journal changes. Do not repair damaged user journals in place.
