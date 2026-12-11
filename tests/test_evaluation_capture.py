"""Public capture CLI contracts; test specimens carry no production authority."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
CLI=ROOT/"scripts/evaluation_capture.py"

class CaptureContracts(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix="capture-contract-")
        self.addCleanup(self.temp.cleanup)
        self.base=Path(self.temp.name)
        self.fixture=self.base/"fixture";self.fixture.mkdir()
        (self.fixture/".gitignore").write_bytes(b"*.pyc\n")
        (self.fixture/"module.py").write_bytes(b"value = 42\n")
        (self.fixture/".git").mkdir();(self.fixture/".git/config").write_bytes(b"excluded Git metadata")
        (self.fixture/"__pycache__").mkdir();(self.fixture/"__pycache__/private.pyc").write_bytes(b"excluded cache")
        self.output=self.base/"capture"
    def run_cli(self,*args):
        return subprocess.run([sys.executable,"-B",str(CLI),*map(str,args)],capture_output=True,text=True,timeout=20)
    def capture(self):
        run=self.run_cli("snapshot","--root",self.fixture,"--output",self.output)
        self.assertEqual(0,run.returncode,run.stderr)
        return json.loads(run.stdout)
    def test_retained_bytes_verify_without_original_fixture(self):
        receipt=self.capture()
        self.assertEqual(2,receipt["file_count"])
        self.assertEqual((self.fixture/"module.py").read_bytes(),(self.output/"files/module.py").read_bytes())
        # Original fixture disappears from its former location; archive identity
        # must remain verifiable without recreating or reading that source.
        self.fixture.rename(self.base/"original-moved")
        run=self.run_cli("verify","--snapshot",self.output,"--sha256",receipt["manifest_sha256"])
        self.assertEqual(0,run.returncode,run.stderr)
    def test_modified_retained_bytes_fail(self):
        receipt=self.capture();(self.output/"files/module.py").write_bytes(b"changed\n")
        self.assertNotEqual(0,self.run_cli("verify","--snapshot",self.output,"--sha256",receipt["manifest_sha256"]).returncode)
    def test_missing_retained_file_fails(self):
        receipt=self.capture();(self.output/"files/module.py").unlink()
        self.assertNotEqual(0,self.run_cli("verify","--snapshot",self.output,"--sha256",receipt["manifest_sha256"]).returncode)
    def test_extra_retained_file_fails(self):
        receipt=self.capture();(self.output/"files/extra.py").write_bytes(b"extra")
        self.assertNotEqual(0,self.run_cli("verify","--snapshot",self.output,"--sha256",receipt["manifest_sha256"]).returncode)
    def test_wrong_or_missing_independent_manifest_pin_fails(self):
        self.capture()
        self.assertNotEqual(0,self.run_cli("verify","--snapshot",self.output,"--sha256","0"*64).returncode)
        self.assertNotEqual(0,self.run_cli("verify","--snapshot",self.output).returncode)
    def test_changed_manifest_and_traversal_fail(self):
        self.capture();path=self.output/"snapshot.json";body=json.loads(path.read_bytes())
        body["files"]["../outside.py"]={"sha256":"0"*64,"bytes":0}
        path.write_text(json.dumps(body))
        pin=hashlib.sha256(path.read_bytes()).hexdigest()
        self.assertNotEqual(0,self.run_cli("verify","--snapshot",self.output,"--sha256",pin).returncode)
    def test_existing_output_is_never_overwritten(self):
        self.output.mkdir();(self.output/"user.txt").write_bytes(b"preserve")
        run=self.run_cli("snapshot","--root",self.fixture,"--output",self.output)
        self.assertNotEqual(0,run.returncode)
        self.assertEqual(b"preserve",(self.output/"user.txt").read_bytes())
    def test_output_inside_fixture_is_rejected(self):
        run=self.run_cli("snapshot","--root",self.fixture,"--output",self.fixture/"capture")
        self.assertNotEqual(0,run.returncode);self.assertFalse((self.fixture/"capture").exists())
    def test_source_junction_cannot_capture_foreign_files(self):
        foreign=self.base/"foreign";foreign.mkdir();(foreign/"private.txt").write_bytes(b"must not capture")
        link=self.fixture/"foreign-link"
        if os.name == "nt":
            run=subprocess.run(["cmd","/c","mklink","/J",str(link),str(foreign)],capture_output=True)
            self.assertEqual(0,run.returncode,"Required Windows junction fixture unavailable")
        else:
            link.symlink_to(foreign,target_is_directory=True)
        self.assertNotEqual(0,self.run_cli("snapshot","--root",self.fixture,"--output",self.output).returncode)
    def test_retained_junction_is_rejected(self):
        receipt=self.capture();foreign=self.base/"foreign";foreign.mkdir()
        link=self.output/"files/foreign-link"
        if os.name == "nt":
            run=subprocess.run(["cmd","/c","mklink","/J",str(link),str(foreign)],capture_output=True)
            self.assertEqual(0,run.returncode)
        else:
            link.symlink_to(foreign,target_is_directory=True)
        self.assertNotEqual(0,self.run_cli("verify","--snapshot",self.output,"--sha256",receipt["manifest_sha256"]).returncode)

    def test_parent_segments_cannot_place_output_inside_source(self):
        other=self.base/"other";other.mkdir()
        run=self.run_cli("snapshot","--root",self.fixture,"--output",other/"../fixture/export")
        self.assertNotEqual(0,run.returncode)
        self.assertFalse((self.fixture/"export").exists(),"Output must be rejected before creating files inside source")
    def test_duplicate_manifest_keys_are_rejected(self):
        self.capture();path=self.output/"snapshot.json"
        raw=path.read_text().replace('"schema_version": 1','"schema_version": 1, "schema_version": 1')
        path.write_text(raw);pin=hashlib.sha256(path.read_bytes()).hexdigest()
        self.assertNotEqual(0,self.run_cli("verify","--snapshot",self.output,"--sha256",pin).returncode)
    def test_partial_capture_without_manifest_is_not_verified(self):
        self.output.mkdir();(self.output/"files").mkdir();(self.output/"files/module.py").write_bytes(b"partial")
        self.assertNotEqual(0,self.run_cli("verify","--snapshot",self.output,"--sha256","0"*64).returncode)

    def test_extra_excluded_metadata_in_retained_archive_fails(self):
        receipt=self.capture();extra=self.output/"files/.git";extra.mkdir()
        (extra/"unexpected.txt").write_bytes(b"undeclared retained file")
        self.assertNotEqual(0,self.run_cli("verify","--snapshot",self.output,"--sha256",receipt["manifest_sha256"]).returncode)

class StoppingContract(unittest.TestCase):
    def test_completed_outcome_requires_explicit_stop_reason(self):
        text=" ".join((ROOT/"SKILL.md").read_text().split())
        self.assertIn("explicitly labelled Stop reason",text)
        self.assertIn("including Completed outcomes",text)
