import tempfile
import unittest
from pathlib import Path
from hosting import bluefrog as b

SOURCE = b.ANCHOR + "client->setPlayer(playerCreature);\nif (!doTutorial) {}\n"


class BlueFrog(unittest.TestCase):
    def test_one_grant_before_both_paths(self):
        installed = b.patch(SOURCE)
        self.assertEqual(installed.count(b.TEMPLATE),1)
        self.assertLess(installed.index(b.TEMPLATE),installed.index("if (!doTutorial)"))
        self.assertEqual(b.patch(installed),installed)

    def test_conflicts(self):
        for source in ["", SOURCE*2, SOURCE+b.TEMPLATE, SOURCE+b.MARK]:
            with self.assertRaises(ValueError):
                b.patch(source)

    def test_private_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            scripts = root/"bin/scripts"
            terminal = scripts/"object/tangible/terminal/terminal_character_builder.lua"
            starter = scripts/"managers/player_creation_manager.lua"
            target = root/b.MANAGER
            for file in (terminal,starter,target):
                file.parent.mkdir(parents=True,exist_ok=True)
            terminal.write_text(b.TEMPLATE)
            starter.write_text(b.TEMPLATE)
            original = SOURCE.replace("\n","\r\n").encode()
            target.write_bytes(original)
            with self.assertRaises(ValueError):
                b.install(root,True)
            starter.write_text("")
            b.install(root)
            self.assertEqual(target.read_bytes(),original)
            b.install(root,True)
            self.assertIn(b"\r\n",target.read_bytes())
            self.assertEqual(b.install(root,True),"Already installed")
