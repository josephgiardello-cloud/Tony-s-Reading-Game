"""Opt-in, local Windows speech. Importing this module never starts audio."""
import base64
import shutil
import subprocess
import sys


class LocalVoice:
    def __init__(self):
        self.enabled = False
        self.executable = None
        self.process = None

    def enable(self):
        if sys.platform != "win32":
            raise RuntimeError("Local voice is currently available on Windows only.")
        executable = shutil.which("powershell.exe")
        if not executable:
            raise RuntimeError("Windows PowerShell is required for local voice.")
        self.executable = executable
        self.enabled = True

    def stop(self):
        process, self.process = self.process, None
        if process is not None:
            if process.poll() is None:
                try:
                    process.terminate()
                except ProcessLookupError:
                    pass
            try:
                process.communicate(timeout=1)
            except subprocess.TimeoutExpired:
                process.kill()
                process.communicate()

    def disable(self):
        self.stop()
        self.enabled = False

    def speak(self, text):
        if not self.enabled or not self.executable:
            raise RuntimeError("Turn on local voice on the home screen first.")
        if not text.strip():
            raise ValueError("There is no text to read.")
        self.stop()
        content = base64.b64encode(text.encode("utf-8")).decode("ascii")
        # Text is encoded as data rather than interpolated as PowerShell code.
        script = (
            "$ErrorActionPreference='Stop'; "
            f"$text=[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('{content}')); "
            "Add-Type -AssemblyName System.Speech; "
            "$voice=New-Object System.Speech.Synthesis.SpeechSynthesizer; "
            "try { $voice.Speak($text) } finally { $voice.Dispose() }"
        )
        command = base64.b64encode(script.encode("utf-16le")).decode("ascii")
        self.process = subprocess.Popen(
            [self.executable, "-NoProfile", "-NonInteractive", "-EncodedCommand", command],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

    def poll_error(self):
        if self.process is None or self.process.poll() is None:
            return None
        process, self.process = self.process, None
        _, error = process.communicate()
        if process.returncode:
            detail = error.decode("utf-8", errors="replace").strip()
            return f"Local voice failed: {detail or 'speech service unavailable'}"
        return None
