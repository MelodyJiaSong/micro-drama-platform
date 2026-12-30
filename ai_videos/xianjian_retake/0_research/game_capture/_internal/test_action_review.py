"""Synthetic checks for the recording timeline. No game, episode or remote service needed."""
import unittest
from action_review import check_segment, points


class ActionReview(unittest.TestCase):
    def setUp(self):
        self.clip = dict(start=10, at=200, stop=300, speed=1, frames=5, index=[0,1,3,4,5],
                         sound=[[220,9],[240,9]])
        self.shots = [dict(gameMs=[200,240], pose=1, poseTime=220, t=.2, end=.24),
                      dict(gameMs=[240,300], pose=3, poseTime=240, t=.24, end=.3)]
        self.events = [(220,'sfx',9),(230,'msg',7),(240,'sfx',9)]
        self.clock = [200,220,240,240,260,280]

    def validate(self):
        return check_segment(self.clip, self.shots, 50, self.events, self.clock)

    def test_same_timestamp_keeps_displayed_state(self):
        self.assertEqual(self.validate(), 5)

    def test_repeated_effect_cannot_be_collapsed(self):
        self.clip['sound'].pop()
        self.assertRaisesRegex(ValueError,'音效',self.validate)

    def test_unseen_short_action(self):
        self.clock.insert(5, 269)
        self.clip['index'][-1] = 6
        self.assertRaisesRegex(ValueError,'短暂',self.validate)

    def test_missing_end(self):
        self.shots.pop()
        self.assertRaisesRegex(ValueError,'收尾',self.validate)

    def test_same_time_unseen_frame(self):
        self.shots[-1]['pose']=2
        self.assertRaisesRegex(ValueError,'关键帧',self.validate)

    def test_shifted_marker(self):
        self.shots[1]['t']+=.02
        self.assertRaisesRegex(ValueError,'错位',self.validate)

    def test_exact_source_path(self):
        page={'navigation':[{'href':'/episode-preview?path=series%2Fshot-20'}]}
        self.assertTrue(points(page,'series/shot-20'))
        self.assertFalse(points(page,'series/shot-2'))


if __name__ == '__main__':
    unittest.main()
