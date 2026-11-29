import importlib.util, json, os, subprocess, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("fetch_data", os.path.join(HERE, "..", "scripts", "fetch_data.py"))
fd = importlib.util.module_from_spec(spec); spec.loader.exec_module(fd)


def git(cwd, *a):
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
    return subprocess.run(["git", "-C", cwd, *a], check=True, capture_output=True, text=True, env=env).stdout


class FetchData(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.origin = os.path.join(self.tmp, "origin.git"); subprocess.run(["git", "init", "-q", "--bare", self.origin], check=True)
        self.work = os.path.join(self.tmp, "work"); subprocess.run(["git", "clone", "-q", self.origin, self.work], check=True, capture_output=True)

    def publish(self, files):
        """what the back end does: one orphan commit with only the data files, force-pushed to `data`"""
        git(self.work, "checkout", "-q", "--orphan", "data"); git(self.work, "rm", "-rq", "--cached", ".", "--ignore-unmatch")
        for name, text in files.items():
            open(os.path.join(self.work, name), "w").write(text); git(self.work, "add", name)
        git(self.work, "commit", "-q", "-m", "data"); git(self.work, "push", "-q", "--force", "origin", "data")

    def test_reads_the_files_the_branch_has(self):
        self.publish({"data.json": '{"generated": "g1"}', "company-data.json": "{}", "notes.txt": "x"})
        got = fd.fetch(self.work)
        self.assertEqual(sorted(got), ["company-data.json", "data.json"])   # only the known data files
        self.assertEqual(json.loads(got["data.json"])["generated"], "g1")

    def test_no_branch_means_no_files_not_an_error(self):
        self.assertEqual(fd.fetch(self.work), {})

    def test_damaged_file_is_skipped_and_write_is_whole(self):
        self.publish({"data.json": '{"generated": "g2"}', "battle-data.json": "{not json"})
        got = fd.fetch(self.work)
        self.assertEqual(sorted(got), ["data.json"])
        out = tempfile.mkdtemp(); fd.write(got, out)
        self.assertEqual(os.listdir(out), ["data.json"])


if __name__ == "__main__":
    unittest.main()
