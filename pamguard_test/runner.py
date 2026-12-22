"""Run PAMGuard headless, the way a user runs it with a saved configuration.

The flags come from PAMGuard's own command-line handling (pamguard/Pamguard.java
and the constants it reads). Not yet run against a real build.
"""
import subprocess
from dataclasses import dataclass
from pathlib import Path

# PamController.shutDownPamguard() exits with the PAMGuard status, and a run
# that finished its files ends in PAM_COMPLETE = 6 (PamController.java).
PAM_COMPLETE = 6

# -batch stops WarnOnce pop-ups that would otherwise wait for a click (WarnOnce.java).
HEADLESS_FLAGS = ["-nogui", "-nosplash", "-batch", "-nolog", "-autostart", "-autoexit"]


@dataclass(frozen=True)
class RunResult:
    returncode: int
    stdout: str
    stderr: str

    @property
    def completed(self) -> bool:
        return self.returncode == PAM_COMPLETE


def build_command(
    launcher: list[str],
    psf: Path,
    wav_folder: Path,
    binary_folder: Path | None = None,
    database_file: Path | None = None,
) -> list[str]:
    """launcher is how to start PAMGuard, e.g. ["java", "-jar", "Pamguard.jar"]."""
    cmd = [*launcher, *HEADLESS_FLAGS, "-psf", str(psf), "-wavfilefolder", str(wav_folder)]
    if binary_folder is not None:
        cmd += ["-binaryfolder", str(binary_folder)]
    if database_file is not None:
        cmd += ["-databasefile", str(database_file)]
    return cmd


def run_pamguard(cmd: list[str], timeout_s: float = 600) -> RunResult:
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_s)
    return RunResult(proc.returncode, proc.stdout, proc.stderr)
