import base64
import subprocess
import unittest
from unittest.mock import MagicMock, patch

from voice import LocalVoice


class LocalVoiceTests(unittest.TestCase):
    def test_voice_is_off_until_enabled_and_is_local_only(self):
        voice = LocalVoice()
        with patch("voice.subprocess.Popen") as popen:
            with self.assertRaises(RuntimeError):
                voice.speak("Hello")
            popen.assert_not_called()
            with patch("voice.sys.platform", "win32"), patch("voice.shutil.which", return_value="powershell.exe"):
                voice.enable()
            process = popen.return_value
            process.poll.return_value = None
            process.communicate.return_value = (None, b"")
            text = "Reader's word; $not_a_command"
            voice.speak(text)
            args = popen.call_args.args[0]
            self.assertIn("-EncodedCommand", args)
            script = base64.b64decode(args[-1]).decode("utf-16le")
            self.assertNotIn(text, script)
            self.assertIn(base64.b64encode(text.encode()).decode(), script)
            self.assertIn("System.Speech", script)
            voice.disable()
            process.terminate.assert_called_once()
            self.assertFalse(voice.enabled)

    def test_macos_uses_local_say_engine_without_shell(self):
        voice = LocalVoice()
        text = "Hello; $not_a_command"
        with patch("voice.sys.platform", "darwin"), \
                patch("voice.shutil.which", return_value="/usr/bin/say"), \
                patch("voice.subprocess.Popen") as popen:
            voice.enable()
            voice.speak(text)
            self.assertEqual(popen.call_args.args[0], ["/usr/bin/say", text])
            self.assertNotIn("shell", popen.call_args.kwargs)

    def test_linux_uses_local_espeak_stdin(self):
        voice = LocalVoice()
        text = "Hello; $not_a_command"
        with patch("voice.sys.platform", "linux"), \
                patch("voice.shutil.which", side_effect=lambda name:
                      "/usr/bin/espeak-ng" if name == "espeak-ng" else None), \
                patch("voice.subprocess.Popen") as popen:
            voice.enable()
            voice.speak(text)
            self.assertEqual(popen.call_args.args[0],
                             ["/usr/bin/espeak-ng", "--stdin"])
            self.assertEqual(popen.call_args.kwargs["stdin"], subprocess.PIPE)
            popen.return_value.stdin.write.assert_called_once_with(text.encode("utf-8"))
            popen.return_value.stdin.close.assert_called_once()

    def test_missing_engine_and_unsupported_platform_are_explicit(self):
        voice = LocalVoice()
        with patch("voice.sys.platform", "linux"), patch("voice.shutil.which", return_value=None):
            with self.assertRaisesRegex(RuntimeError, "espeak"):
                voice.enable()
        with patch("voice.sys.platform", "android"):
            with self.assertRaisesRegex(RuntimeError, "not supported"):
                voice.enable()
        self.assertFalse(voice.enabled)

    def test_speech_error_is_explicit(self):
        voice = LocalVoice()
        process = MagicMock()
        process.poll.return_value = 1
        process.returncode = 1
        process.communicate.return_value = (None, b"no voice installed")
        voice.process = process
        self.assertIn("no voice installed", voice.poll_error())
        self.assertIsNone(voice.process)


if __name__ == "__main__":
    unittest.main()
