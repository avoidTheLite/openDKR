import unittest
from pathlib import Path
from dkr.knowledge.model import read,RULES
try:
    from jsonschema import Draft202012Validator
except ImportError:
    Draft202012Validator=None
root=Path(__file__).resolve().parents[1]

class Schema(unittest.TestCase):
    def test_rule_alignment(self):
        s=read(root/'dkr/knowledge/schema.json')['properties']
        self.assertEqual(s['records']['items']['properties']['kind']['enum'],RULES['kinds'])
        self.assertEqual(s['links']['items']['properties']['rel']['enum'],RULES['relations'])
        self.assertEqual(s['version']['const'],RULES['version'])

    @unittest.skipUnless(Draft202012Validator,'Install jsonschema to independently cross-check JSON Schema')
    def test_shape(self):
        schema=read(root/'dkr/knowledge/schema.json')
        Draft202012Validator.check_schema(schema)
        validator=Draft202012Validator(schema)
        for name in ['atlas','history','software']:
            doc=read(root/'examples'/name/'knowledge.json')
            validator.validate(doc)
            doc['records'][0]['content']={'value':0,'ref':'repo://a/b','revision':'1'}
            self.assertFalse(validator.is_valid(doc))
