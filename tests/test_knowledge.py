import unittest
import copy
from pathlib import Path
from dkr.knowledge.model import validate, pack, read, RULES

def fixture(name):
    return read(Path(__file__).resolve().parents[1]/'examples'/name/'knowledge.json')

def ids(p):
    return [r['id'] for r in p['records']]

class Contract(unittest.TestCase):
    def setUp(self):
        self.a=fixture('atlas')
        self.h=fixture('history')
        self.s=fixture('software')

    def test_catalog_handles_chain_and_isolate(self):
        self.assertEqual(len(validate(self.a)),8)
        self.assertEqual(ids(pack(self.a,['loose'])),['loose'])

    def test_collection_stays_small(self):
        p=pack(self.a,['register'])
        self.assertEqual(ids(p),['register'])
        self.assertEqual(p['outside'],['population'])

    def test_inline_and_database(self):
        p=pack(self.a,['estimate'])
        self.assertEqual(ids(p),['estimate','north','units'])
        self.assertEqual(p['records'][2]['content']['value'][0]['unit'],'persons')
        self.assertEqual(p['records'][1]['content']['ref'],'db://atlas/population')

    def test_storage_move_keeps_identity(self):
        old=pack(self.a,['estimate'])
        validate(self.a)['units']['content']={'ref':'repo://data/units.csv','revision':'r2'}
        new=pack(self.a,['estimate'])
        self.assertEqual((ids(old),old['links']),(ids(new),new['links']))

    def test_utf8_limit(self):
        c=validate(self.a)['units']['content']
        c['value']='é'*3
        validate(self.a,dict(RULES,inlineBytes=8))
        with self.assertRaises(ValueError):validate(self.a,dict(RULES,inlineBytes=7))

    def test_multiple_views_one_source(self):
        p=pack(self.h,['scene'])
        self.assertEqual(ids(p).count('diary'),1)
        self.assertEqual({e['meta']['role'] for e in p['links'] if e['to']=='diary'},{'primary','secondary'})
        self.assertTrue(any(e['rel']=='contradicts' for e in p['links']))

    def test_discovered_not_implicitly_consumed(self):
        p=pack(self.h,['scene'])
        self.assertNotIn('lead',ids(p))
        self.assertIn('lead',p['outside'])

    def test_software_trace(self):
        root='APP-CSV-LIMIT-UC-001'
        self.assertEqual({e['rel'] for e in self.s['links'] if e['to']==root},{'validates','implements'})
        p=pack(self.s,['result',root])
        self.assertEqual(len(ids(p)),4)
        self.assertEqual(ids(p).count(root),1)

    def test_no_implicit_outcome(self):
        self.s['records'].pop()
        self.s['links']=self.s['links'][:2]
        self.assertFalse(any(r['kind']=='assessment' for r in validate(self.s).values()))

    def test_deterministic(self):
        a=pack(self.h,['closure','crossing'])
        self.h['records'].reverse()
        self.h['links'].reverse()
        self.assertEqual(a,pack(self.h,['crossing','closure','closure']))

    def test_duplicate_ids_and_locator(self):
        row=copy.deepcopy(self.a['records'][0])
        self.a['records'].append(row)
        with self.assertRaises(ValueError):validate(self.a)
        row['id']='alias'
        with self.assertRaises(ValueError):validate(self.a)

    def test_broken_target(self):
        self.h['links'][0]['to']='missing'
        with self.assertRaises(ValueError):validate(self.h)

    def test_broken_root(self):
        with self.assertRaises(ValueError):pack(self.h,['missing'])

    def test_cycle_rules(self):
        for rel in ['contains','derivedFrom','references']:
            self.a['links']=[{'from':a,'to':b,'rel':rel,'basis':'derived'} for a,b in [('north','population'),('population','north')]]
            if rel=='references': self.assertEqual(ids(pack(self.a,['north'])),['north','population'])
            else:
                with self.assertRaises(ValueError):validate(self.a)

    def test_invalid_content(self):
        for c in [{},{'ref':'repo://a/b'},{'value':1,'ref':'db://a/b','revision':'1'},
                  {'ref':'repo://a/../b','revision':'2'},{'ref':'https://user@a/b','revision':'2'}]:
            self.a['records'][0]['content']=c
            with self.assertRaises(ValueError):validate(self.a)

    def test_configurable_vocabulary(self):
        self.a['records'][0]['kind']='museum'
        with self.assertRaises(ValueError):validate(self.a)
        validate(self.a,dict(RULES,kinds=RULES['kinds']+['museum']))
