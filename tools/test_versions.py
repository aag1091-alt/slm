import json, unittest
from versions import aggregate, collect, SIZES

class VersionTests(unittest.TestCase):
    def setUp(self):
        self.files={'qwen-skills-v13.zip':'2026-12-01','qwen-skills-v14.zip':'2026-12-02','paired14.json':'2026-12-03','README.md':'2026-12-04'}
        self.scores={'v13':dict(correct=444,requests=512,pairs=256),'v14':dict(correct=449,requests=512,pairs=256)}
    def run_check(self):
        return aggregate(collect('qwen',self.files,lambda _:json.dumps(self.scores))['qwen'])
    def test_later_score(self):
        self.assertEqual(self.run_check(),('v14',['v14'],449))
    def test_missing(self):
        del self.scores['v14']
        self.assertEqual(self.run_check(),('v14',['v13'],444))
    def test_unreleased(self):
        del self.files['qwen-skills-v14.zip']
        self.assertEqual(self.run_check(),('v13',['v13'],444))
    def test_tie(self):
        self.scores['v14']['correct']=444
        self.assertEqual(self.run_check(),('v14',['v13','v14'],444))
    def test_failures(self):
        for changes in [dict(requests=108),dict(pairs=257),dict(errors=['invalid']),dict(exit_code=2)]:
            with self.subTest(changes=changes):
                self.scores['v14']=dict(dict(correct=512,requests=512,pairs=256),**changes)
                self.assertEqual(self.run_check(),('v14',['v13'],444))
    def test_invalid(self):
        for val in [True,-1,513,'not a score']:
            self.scores['v14']['correct']=val
            with self.assertRaises(ValueError):self.run_check()
    def test_inkling(self):
        files={'adapter_model.safetensors':'2026-12-01','checkpoints/v400/adapter_model.safetensors':'2026-12-02'}
        report='| Checkpoint | Bench214 |\n| v71 | 203/214 |\n| v400 | 211/214 |\n| v401 | 214/214 |'
        self.assertEqual(aggregate(collect('inkling',files,lambda _:report)['inkling']),('v400',['v400'],211))
    def test_five_sizes(self):
        files={f'mini-{size}-v12.zip':'2026-12-01' for size in SIZES}
        files.update({'mini-5M-mix90.zip':'2026-12-03','mini-skills-v12.csv':'2026-12-02'})
        report='system,exact\n'+''.join(f'12-{size},501\n' for size in SIZES)
        groups=collect('mini',files,lambda _:report)
        self.assertEqual(aggregate(groups['5M']),('mix90',['v12'],501))
        self.assertEqual(aggregate(groups['1M']),('v12',['v12'],501))

if __name__=='__main__':unittest.main()
