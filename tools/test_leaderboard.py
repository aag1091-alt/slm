import unittest
from leaderboard import grade,tests,key

class Leaderboard(unittest.TestCase):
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
