import unittest
from pathlib import Path
from studio import command, PLATFORMS, COPY

class StudioTests(unittest.TestCase):
    def test_portrait_command(self):
        args = command(Path("input.mov"), Path("out.mp4"), "portrait", 30, 2)
        self.assertIn("scale=1080:1920", args[args.index("-vf")+1])
        self.assertIn("-n", args)
        self.assertEqual(args[args.index("-t")+1], "30")

    def test_landscape_command(self):
        args = command(Path("input.mov"), Path("out.mp4"), "landscape", 15, 0)
        self.assertIn("scale=1920:1080", args[args.index("-vf")+1])

    def test_platform_mapping(self):
        self.assertEqual(len(PLATFORMS), 6)
        for language, shape, portal in PLATFORMS.values():
            self.assertIn(language, COPY)
            self.assertIn(shape, ("portrait", "landscape"))
            self.assertTrue(portal.startswith("https://"))

if __name__ == "__main__":
    unittest.main()
