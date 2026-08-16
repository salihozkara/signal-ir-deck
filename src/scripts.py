"""Execute user-supplied Python snippets with a timeout."""

from __future__ import annotations

import io
import threading
import traceback
from contextlib import redirect_stderr, redirect_stdout


def execute_script(code: str, timeout: float = 5.0) -> tuple[bool, str]:
    if not (code or "").strip():
        return False, "Empty script"

    stdout = io.StringIO()
    stderr = io.StringIO()
    error: list[str] = []

    def runner() -> None:
        try:
            with redirect_stdout(stdout), redirect_stderr(stderr):
                exec(  # noqa: S102 - intentional user script execution
                    code,
                    {"__builtins__": __builtins__},
                    {},
                )
        except Exception:
            error.append(traceback.format_exc())

    thread = threading.Thread(target=runner, daemon=True)
    thread.start()
    thread.join(timeout)
    if thread.is_alive():
        return False, f"Script timed out after {timeout:.0f}s"

    output = (stdout.getvalue() + stderr.getvalue()).strip()
    if error:
        return False, (output + "\n" + error[0]).strip()
    return True, output
