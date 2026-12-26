"""Check the actual Elden driver and device tree after patch application."""
from pathlib import Path
import sys
import unittest


class EldenHaptics(unittest.TestCase):
    def test_aw86937_probe(self):
        driver = (tree / "drivers/input/misc/aw86927.c").read_text()
        self.assertRegex(driver, r"#define\s+AW86937_CHIPID\s+0x9370\b")
        self.assertIn('"awinic,aw86927"', driver)
        probe = driver.partition("case AW86937_CHIPID:")[2].partition("break;")[0]
        self.assertIn("haptics->model = AW86937;", probe)

    def test_both_actuators(self):
        dts = (tree / "arch/arm64/boot/dts/qcom/sm8750-lenovo-elden.dts").read_text()
        for side, address in (("left", "5a"), ("right", "5b")):
            with self.subTest(address=address):
                marker = f"haptics_{side}: haptic-controller@{address} {{"
                self.assertIn(marker, dts)
                node = dts.split(marker, 1)[1].split("};", 1)[0]
                self.assertIn('"awinic,aw86937", "awinic,aw86927"', node)
                self.assertIn('firmware-name = "awinic/y700-gen4-haptic.bin";', node)


if __name__ == "__main__":
    tree = Path(sys.argv.pop(1))
    unittest.main()
