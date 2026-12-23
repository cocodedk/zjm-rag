"""zjm-project reindex when it is cut off, or when a file changes while it runs."""
from skillbase import SkillBase

LOCKER_STUB = """#!/bin/sh
[ "$1" = locker-list ] && [ -e "$HOME/made" ] && echo "mine  1 files  1 bytes"
[ "$1" = locker-create ] && touch "$HOME/made"
[ "$1" = locker-drop ] && rm "$HOME/made"
[ "$1" = file-add ] && { [ -e "$HOME/fail" ] && exit 1; sleep 0.05; touch "$HOME/project/docs/during.md"; }
exit 0
"""


class ReindexTest(SkillBase):
    def setUp(self):
        super().setUp()
        (self.tmp / "bin/zjm").write_text(LOCKER_STUB)

    def test_a_run_cut_off_halfway_can_be_run_again(self):
        (self.tmp / "fail").touch()
        self.assertNotEqual(self.run_script("reindex").returncode, 0)
        self.assertTrue((self.tmp / "made").exists())
        (self.tmp / "fail").unlink()
        r = self.run_script("reindex")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_a_file_changed_during_the_run_is_stale(self):
        self.assertEqual(self.run_script("reindex").returncode, 0)
        self.assertIn("STALE", self.run_script("find", "who approves?").stderr)
