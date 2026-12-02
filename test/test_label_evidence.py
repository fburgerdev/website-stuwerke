import unittest

from pipeline.label_evidence import duesseldorf_notes


def component(directory, code):
    return (f'<table class="article-component-header"></table>'
            f'<table class="components"><tr><td><img class="allergenimage" '
            f'src="images\\{directory}\\{code}.png\r\n"></td></tr></table>')


class DuesseldorfEvidenceTest(unittest.TestCase):
    def test_species_and_mixed_counters(self):
        beef = component("additives", 14)
        self.assertEqual(duesseldorf_notes(beef), ["Fleisch"])
        self.assertEqual(duesseldorf_notes(beef + component("additives", 13)), ["Fleisch"])
        self.assertEqual(duesseldorf_notes(beef + component("allergens", 14)), [])

    def test_unknown_additive_missing_components_and_header_icons(self):
        self.assertEqual(duesseldorf_notes(component("additives", 18)), [])
        self.assertEqual(duesseldorf_notes('<img src="images/additives/4.png">'), [])
        self.assertEqual(duesseldorf_notes(component("additives", 4) +
                                         '<table class="article-component-header"></table>'), [])
