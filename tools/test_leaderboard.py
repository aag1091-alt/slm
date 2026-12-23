import unittest
from unittest.mock import patch
import refresh_stats
from leaderboard import grade,tests,key

class Leaderboard(unittest.TestCase):
    def test_scoped_reads(self):
        with patch.dict('os.environ', GH_TOKEN='unit-test'), patch('urllib.request.urlopen') as fetch:
            fetch.return_value.__enter__.return_value.read.return_value = b'[]'
            for url, allowed in [
                (refresh_stats.ISSUES+'state=open', True),
                (refresh_stats.API+'commits', True),
                (refresh_stats.HUB+'models', False),
                (refresh_stats.RAW+'main/results', False),
                ('https://api.github.com/repos/aag1091-alt/slm/issues-elsewhere', False),
            ]:
                self.assertEqual(refresh_stats.get(url), [])
                req = fetch.call_args.args[0]
                self.assertEqual(req.has_header('Authorization'), allowed)
                self.assertNotIn('Authorization', req.headers)

    def test_regrade(self):
        for track,score,verify in [('quick',9,9),('full',86,25)]:
            choices='.'.join(key[k]['net'] for k in tests[track])
            issue=dict(number=5,state='open',user={'login':'fixture'},
                       body='NetConfig challenge v1\r\n'+track+'\r\nFixture 4B\r\n'+choices+'\r\nClaimed 100%')
            result=grade(issue)
            self.assertEqual((result['score'],result['verify']),(score,verify))
            self.assertIsNone(grade(dict(issue,state='closed')))
            self.assertIsNone(grade(dict(issue,body=issue['body'].replace('Fixture','<script>'))))
            self.assertIsNone(grade(dict(issue,body=issue['body'].replace(choices,'A'))))

if __name__=='__main__':
    unittest.main()
