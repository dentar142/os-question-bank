"""Build the sample in isolation so the published HTML is never modified."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class AnswerValidation(unittest.TestCase):
    def test_choice_answers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / "src", root / "src")
            data = json.loads((ROOT / "data/course.sample.json").read_text(encoding="utf8"))
            source = root / "course.json"
            output = root / "题库.html"
            for kind, answer, valid in [
                ("单选题", ["A"], True),
                ("判断题", ["A", "B"], False),
                ("单选题", ["A", "B"], False),
                ("单选题", "A", False),
                ("多选题", ["A", "A"], False),
                ("多选题", ["B", "A"], True),
            ]:
                with self.subTest(kind=kind, answer=answer):
                    data["questions"] = [dict(id="q1", ch=1, kind=kind, q="Example",
                                              opts=[["A", "Yes", "是"], ["B", "No", "否"]],
                                              ans=answer)]
                    source.write_text(json.dumps(data), encoding="utf8")
                    output.write_text("unchanged", encoding="utf8")
                    proc = subprocess.run([sys.executable, "-X", "utf8", "src/build.py", str(source)],
                                          cwd=root, capture_output=True)
                    self.assertEqual(proc.returncode, 0 if valid else 1, proc.stderr)
                    self.assertFalse(proc.stderr)
                    self.assertEqual(output.read_text(encoding="utf8") == "unchanged", not valid)
