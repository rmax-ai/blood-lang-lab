"""Synthetic byte-level acceptance cases for the log analyzer."""


def cases() -> list[tuple[str, bytes, bytes, int]]:
    empty = b"info=0 warn=0 error=0 unknown=0\n"
    info = b"info=1 warn=0 error=0 unknown=0\n"
    return [
        ("empty", b"", empty, 0),
        ("blank", b"\n \t\r\n  ", empty, 0),
        ("info", b"INFO\n", info, 0),
        ("crlf", b"  WARN\tfirst\r\n\r\nWARN  \r\n", b"info=0 warn=2 error=0 unknown=0\n", 0),
        ("missing-final-lf", b"ERROR failed", b"info=0 warn=0 error=1 unknown=0\n", 0),
        (
            "exact-first-token",
            b"info\nWarn\nERROR:\nINFORMATION\nDEBUG ERROR\nINFO WARN ERROR\n",
            b"info=1 warn=0 error=0 unknown=5\n",
            0,
        ),
        (
            "unicode",
            "\u2003INFO\u00a0café\nWARN 雪\nERROR 🚨\n未知\n\u2003\n".encode("utf-8"),
            b"info=1 warn=1 error=1 unknown=1\n",
            0,
        ),
        ("long-line", b"INFO " + b"x" * 65537 + b"\n", info, 0),
        ("over-limit", b"x" * (16 * 1024 * 1024 + 1), b"", 1),
        ("invalid-start", b"\xff\nINFO\n", b"", 2),
        ("invalid-message", b"WARN\nINFO bad\x80text\nERROR\n", b"", 2),
        ("truncated-utf8", b"INFO\n" * 14000 + b"ERROR \xe2\x82", b"", 2),
    ]
