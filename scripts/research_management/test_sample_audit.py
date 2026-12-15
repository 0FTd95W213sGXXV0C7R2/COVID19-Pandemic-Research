import unittest
from sample_audit import required_sample, make_plan

class SampleTests(unittest.TestCase):
    def test_sizes(self):
        for n,k in [(1,1),(38,37),(109,85),(1000,258),(34088,297),(59970,298)]:
            self.assertEqual(required_sample(n)[0],k)
    def test_reproducibility(self):
        ids=[str(i) for i in range(1000)]
        args=dict(reason="test",actor="test",population="test",source_version="v1")
        a=make_plan(ids,42,**args)
        b=make_plan(ids[::-1],42,**args)
        self.assertEqual(a["selected_ids"],b["selected_ids"])
        self.assertEqual(a["population_sha256"],b["population_sha256"])
        self.assertEqual(len(set(a["selected_ids"])),258)
        self.assertNotEqual(a["selected_ids"],make_plan(ids,43,**args)["selected_ids"])
    def test_census(self):
        a=make_plan(["a","b"],1,full=True,reason="risk",actor="test",population="test",source_version="v1")
        self.assertEqual(a["k"],2)
    def test_invalid(self):
        with self.assertRaises(ValueError):
            make_plan(["a","a"],1)
        with self.assertRaises(ValueError):
            required_sample(0)

if __name__ == "__main__":
    unittest.main()
