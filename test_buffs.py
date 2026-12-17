import unittest
from hosting import buffs as b


class BuffInstaller(unittest.TestCase):
    def test_layout(self):
        menu = b.LUA_ANCHOR
        handler = b.HEADER+"\n"+b.CPP_ANCHOR
        manager = "\n".join(f"doEnhanceCharacter(0x{i}, player, amount, duration, BuffType::{kind}, {i})"
                            for i,kind in enumerate(["MEDICAL"]*6+["PERFORMANCE"]*3))
        installed = b.prepare(menu,handler,manager)
        self.assertEqual(installed,b.prepare(*installed,manager))
        self.assertNotIn("BN_EFFECT_IDS",installed[1])
        self.assertEqual(installed[0].count('"bn_'),5)
        for bad in ["",manager+manager,manager.replace("0x1","0x2")]:
            with self.assertRaises(ValueError):
                b.prepare(menu,handler,bad)
        with self.assertRaises(ValueError):
            b.prepare(installed[0],handler,manager)
