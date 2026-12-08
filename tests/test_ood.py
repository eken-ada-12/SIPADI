import unittest

import numpy as np
from PIL import Image, ImageFilter

from ml.ood import assess_ood, image_quality_metrics, load_calibration, softmax_scores


class SoftmaxScoresTests(unittest.TestCase):
    def test_confident_logits(self):
        scores = softmax_scores([10.0, 0.0, 0.0])
        self.assertGreater(scores["max_prob"], 0.99)
        self.assertLess(scores["entropy"], 0.1)
        self.assertGreater(scores["margin"], 0.9)

    def test_uniform_logits_are_uncertain(self):
        scores = softmax_scores([0.0, 0.0, 0.0, 0.0])
        self.assertAlmostEqual(scores["max_prob"], 0.25, places=5)
        self.assertGreater(scores["entropy"], 1.0)


class QualityMetricsTests(unittest.TestCase):
    def test_blurred_image_has_low_sharpness(self):
        base = Image.new("RGB", (256, 256), (30, 150, 60))
        blurred = base.filter(ImageFilter.GaussianBlur(20))
        self.assertLess(image_quality_metrics(blurred)["sharpness"], 10.0)

    def test_green_image_has_high_green_fraction(self):
        green = Image.new("RGB", (128, 128), (20, 160, 40))
        self.assertGreater(image_quality_metrics(green)["green_fraction"], 0.9)

    def test_gray_image_has_no_green(self):
        gray = Image.new("RGB", (128, 128), (120, 120, 120))
        self.assertLess(image_quality_metrics(gray)["green_fraction"], 0.01)


class AssessOODTests(unittest.TestCase):
    def setUp(self):
        self.calib = {
            "energy_min": 2.0,
            "entropy_max": 1.7,
            "maxprob_min": 0.25,
            "sharpness_min": 15.0,
            "brightness_min": 25.0,
            "brightness_max": 245.0,
            "green_fraction_min": 0.02,
        }
        self.good_scores = {"energy": 4.0, "entropy": 0.2, "max_prob": 0.95, "margin": 0.9}
        self.good_quality = {"sharpness": 120.0, "brightness": 140.0, "green_fraction": 0.6}

    def test_good_image_not_ood(self):
        result = assess_ood(self.good_scores, self.good_quality, self.calib)
        self.assertFalse(result["is_ood"])
        self.assertEqual(result["reasons"], [])

    def test_low_energy_flagged(self):
        scores = {**self.good_scores, "energy": 1.0}
        result = assess_ood(scores, self.good_quality, self.calib)
        self.assertTrue(result["is_ood"])

    def test_blur_flagged(self):
        quality = {**self.good_quality, "sharpness": 1.0}
        result = assess_ood(self.good_scores, quality, self.calib)
        self.assertTrue(result["is_ood"])
        self.assertTrue(any("buram" in r for r in result["reasons"]))

    def test_disabled_never_ood(self):
        result = assess_ood({"energy": -5, "entropy": 5, "max_prob": 0, "margin": 0},
                            {"sharpness": 0, "brightness": 0, "green_fraction": 0},
                            self.calib, enabled=False)
        self.assertFalse(result["is_ood"])


class LoadCalibrationTests(unittest.TestCase):
    def test_missing_file_uses_defaults(self):
        calib = load_calibration("does-not-exist.json")
        self.assertIn("energy_min", calib)
        self.assertGreater(calib["energy_min"], 0)


if __name__ == "__main__":
    unittest.main()
