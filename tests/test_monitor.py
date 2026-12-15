import unittest
from monitor import capture,packet,demo
class Tests(unittest.TestCase):
    def test_normal(self):
        c=capture({'rate_limits':{'five_hour':{'used_percentage':23.5,'resets_at':2000},'seven_day':{'used_percentage':100,'resets_at':3000}}},1000)
        p=packet(c,1010); self.assertEqual(p['primary']['remaining'],76.5); self.assertEqual(p['primary']['reset'],990); self.assertEqual(p['secondary']['remaining'],0)
    def test_missing(self): self.assertEqual(packet(capture({},1000),1000)['status'],'error')
    def test_expired(self):
        c=capture({'rate_limits':{'five_hour':{'used_percentage':50,'resets_at':1010}}},1000)
        self.assertEqual(packet(c,1011)['status'],'error')
    def test_stale(self):
        c=capture({'rate_limits':{'five_hour':{'used_percentage':50,'resets_at':9000}}},1000)
        self.assertEqual(packet(c,1901)['status'],'error')
    def test_demo(self): self.assertEqual(demo(60)['status'],'demo')
if __name__=='__main__': unittest.main()
