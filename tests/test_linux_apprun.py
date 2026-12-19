"""Exercise AppImage dispatch with a fake packaged brain and client."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.skipif(sys.platform == "win32", reason="AppRun is a POSIX shell script")
ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BRAIN = "ws://127.0.0.1:8765/v1/session"
CUSTOM_BRAIN = "ws://127.0.0.1:18765/v1/session"


@pytest.fixture
def appimage(tmp_path):
    appdir = tmp_path / "Freefall AppDir"
    (appdir / "python/bin").mkdir(parents=True)
    (appdir / "usr/bin").mkdir(parents=True)
    wrapper = appdir / "AppRun"
    shutil.copyfile(ROOT / "clients/linux/packaging/AppRun", wrapper)

    def executable(path, script):
        path.write_text(script, encoding="utf-8")
        path.chmod(0o755)

    executable(appdir / "usr/bin/freefall-linux", '#!/bin/sh\nprintf "%s\\n" "$@"\n')
    executable(
        appdir / "python/bin/python3",
        """#!/bin/sh
case "$3" in
  *connect_ex*) printf 'probe\\n' >> "$APPIMAGE_TRACE"; exit "$APPIMAGE_PROBE_STATUS" ;;
  *) printf 'start\\n' >> "$APPIMAGE_TRACE"; exit 1 ;;
esac
""",
    )

    def run(*args, local_brain=True, desktop_context=False):
        trace = tmp_path / "trace"
        trace.unlink(missing_ok=True)
        env = {**os.environ, "APPIMAGE_TRACE": str(trace), "APPIMAGE_PROBE_STATUS": "0" if local_brain else "1"}
        command = ["sh", str(wrapper), *args]
        if desktop_context:
            env["APPIMAGE"] = str(appdir / "Embedded.AppImage")
            env["FREEFALL_APP_PYTHON"] = str(appdir / "python/bin/python3")
            command = ["sh", "-c", 'exec 0<&-; exec "$@"', "closed-stdin", *command]
        result = subprocess.run(
            command,
            env=env,
            capture_output=True,
            text=True,
            timeout=10,
        )
        events = trace.read_text().splitlines() if trace.exists() else []
        return result, events

    return run


@pytest.mark.parametrize(
    "args",
    [
        ("--brain", CUSTOM_BRAIN),
        ("--text", "use a custom brain", "--brain", CUSTOM_BRAIN),
        ("--brain", DEFAULT_BRAIN, "--brain", CUSTOM_BRAIN),
        ("--yes", "--max-width", "1280", "--brain", CUSTOM_BRAIN),
        ("--brain", CUSTOM_BRAIN, "--max-width", "1280", "--yes"),
        ("--max-width=1280", "--brain", CUSTOM_BRAIN),
        ("--brain", CUSTOM_BRAIN, "--max-width=1280"),
        ("--tts", "system", "--brain", CUSTOM_BRAIN),
        ("--brain", CUSTOM_BRAIN, "--tts", "off"),
    ],
)
def test_explicit_nondefault_brain_goes_directly_to_the_client(appimage, args):
    result, events = appimage(*args, local_brain=False)
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == list(args)
    assert events == []


@pytest.mark.parametrize(
    "args",
    [
        ("--text", "--brain"),
        ("--brain", DEFAULT_BRAIN),
        ("--brain", CUSTOM_BRAIN, "--brain", DEFAULT_BRAIN),
    ],
)
def test_default_brain_still_checks_the_bundled_endpoint(appimage, args):
    result, events = appimage(*args)
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == list(args)
    assert events == ["probe"]


def test_terminal_free_custom_brain_starts_only_the_rust_client(appimage):
    args = ("--brain", CUSTOM_BRAIN, "--text", "hello")
    result, events = appimage(*args, local_brain=False, desktop_context=True)
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == list(args)
    assert events == []
