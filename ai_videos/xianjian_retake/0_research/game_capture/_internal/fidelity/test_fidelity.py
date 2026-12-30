import unittest
from pathlib import Path
import json
import numpy as np

from check import check_rows, verify
from scan import detect
from report import lit_count

class CaptureTest(unittest.TestCase):
    def test_find_without_region(self):
        def frames():
            for i,light in enumerate([100,80,60,80,100,80,60,80,100]):
                im=np.full((50,70,3),55,np.uint8)
                im[27:30,39:50]=light
                yield 100*i,im
        pulse,=detect(frames())['pulses']
        self.assertEqual(pulse['box'],(39,27,11,3))
        self.assertEqual(pulse['repeat'],400)
        self.assertEqual(pulse['pixels'],33)

    def test_global_light_is_not_local(self):
        full=lambda v:np.full((60,80,3),v,np.uint8)
        detected=detect((i*100,full(v)) for i,v in enumerate([40,200]*5))
        self.assertEqual(len(detected['wide']),9)
        self.assertFalse(detected['pulses'])

    def test_dither_is_not_stillness(self):
        a=np.zeros((40,40,3),np.uint8)
        b=a.copy()
        b[::4,::4]=200
        result=detect([(1,a),(2,b)])
        self.assertEqual(result['scattered'][0][-1],100)
        self.assertEqual(result['changes'],[])

    def test_incomplete_or_unsorted_sequence(self):
        im=np.full((20,40,3),100,np.uint8)
        for sequence in [[(2,im)],[(2,im),(1,im)]]:
            with self.assertRaises(ValueError):
                detect(sequence)

    def test_cropped_actor_marker_does_not_prove_count(self):
        a=np.zeros((100,100,3),np.uint8)
        a[10:24,0:30]=(222,232,84)
        with self.assertRaises(ValueError):
            lit_count(a)
        a[:,:3]=0
        self.assertEqual(lit_count(a),1)
        a[60:80,10:35]=(222,232,84)
        self.assertEqual(lit_count(a),2)

    def test_gaps_rejected_and_adaptations_do_not_block(self):
        src=[dict(t=0,end=2),dict(t=2,end=4)]
        row={'id':'x','title':'事件','state':'改编','parts':[1,2],'from':0,'at':1,'to':2,
             'source':'原文','screen':'画面','decision':'有意省略','owner':'导演','shots':['a'],'show':'a'}
        self.assertEqual(check_rows([row],src,{'a'}),[])
        for patch in [dict(parts=[1]),dict(shots=['z']),dict(at=4),dict(decision=''),dict(state='')]:
            with self.assertRaises(ValueError):
                check_rows([dict(row,**patch)],src,{'a'})
        self.assertEqual(len(check_rows([dict(row,state='偏差')],src,{'a'})),1)

    def test_frozen_failed_edit(self):
        path=Path(__file__).parent/'lotus/report.json'
        data=json.loads(path.read_bytes())
        self.assertEqual(data['alerts'],['signal'])
        self.assertEqual(data['signal']['measured'],{'s37_st21':4,'s37_st25':4})
        self.assertEqual(data['signal']['sourceCount'],1)
        self.assertEqual(data['signal']['period'],1200)
        self.assertEqual(len(verify(path)),5)

if __name__=='__main__':
    unittest.main()
