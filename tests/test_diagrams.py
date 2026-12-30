import json
from pathlib import Path
import unittest
from xml.etree import ElementTree

COMPONENT = Path(__file__).resolve().parents[1] / "custom_components/pellet_hopper"


class DiagramTest(unittest.TestCase):
    def test_measurement_labels(self):
        for shape, letters in (("tapered_bottom", "ABCD"), ("flat", "ABD")):
            svg = ElementTree.parse(COMPONENT / "diagrams" / f"{shape}.svg")
            self.assertEqual([node.text for node in svg.findall(".//{*}text")], list(letters))

        for path in (COMPONENT / "translations").glob("*.json"):
            translations = json.loads(path.read_text())
            for flow, step in (("config", "user"), ("config", "reconfigure"), ("options", "init")):
                form = translations[flow]["step"][step]
                if flow == "config":
                    sections = form["sections"]
                    self.assertEqual(list(sections), ["hopper_type", "dimensions"])
                    description = sections["hopper_type"]["data_description"]["shape"]
                    self.assertNotIn("{diagram}", form.get("description", ""))
                    form = sections["dimensions"]
                else:
                    description = form["description"]
                self.assertIn("]({diagram})", description)
                keys = ["width_cm", "straight_height_cm", "taper_height_cm", "offset_cm"]
                for key, letter in zip(keys, "ABCD"):
                    if flow == "config" or letter == "D":
                        self.assertTrue(form["data"][key].startswith(letter + " · "))
