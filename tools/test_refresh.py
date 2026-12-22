import unittest
from refresh_stats import ORIGINAL, INK, stable, scores

class RefreshTests(unittest.TestCase):
    def test_rotation(self):
        items = [dict(id='aag1091/'+repo,createdAt=f'2026-01-0{i}',downloads=0)
                 for i,repo in enumerate(ORIGINAL,1)]
        def publish(repo,tags):
            items.append(dict(id='aag1091/netconfig-'+repo,createdAt='2026-12-30',tags=tags,downloads=20))
        publish('Experiment',[])
        publish('rc',['netconfig-experimental','netconfig-stable'])
        self.assertEqual(stable(items)[0]['repo'],INK)
        publish('new',['netconfig-stable','netconfig-version-v2','netconfig-release-2026-02-01'])
        chosen = stable(items)
        self.assertEqual(len(chosen),3)
        self.assertEqual(chosen[0]['version'],'v2')
        self.assertNotIn(INK,[r['repo'] for r in chosen])
        items[0]['tags']=['netconfig-stable','netconfig-version-v72','netconfig-release-2026-03-01']
        self.assertEqual(stable(items)[0]['version'],'v72')

    def test_scores(self):
        csv = 'checkpoint,track,correct,total\nv71,test,1,2\n'
        self.assertEqual(scores(csv)['v71']['test'],[1,2])
        for extra in ['v71,test,1,2','new,test,3,2','new,test,1,4']:
            with self.assertRaises(ValueError):
                scores(csv+extra)

if __name__ == '__main__':
    unittest.main()
