import unittest

from srt_subtitle_timing_audit import audit


GOOD = """1
00:00:01,000 --> 00:00:02,000
Hello

2
00:00:02,000 --> 00:00:03,500
World
"""


class SrtAuditTests(unittest.TestCase):
    def test_valid_cues(self):
        self.assertEqual(audit(GOOD), [])

    def test_overlap(self):
        result = audit(GOOD.replace("00:00:02,000 --> 00:00:03,500", "00:00:01,900 --> 00:00:03,500"))
        self.assertTrue(any("overlaps previous cue" in issue for issue in result))

    def test_duplicate_number(self):
        result = audit(GOOD.replace("\n2\n", "\n1\n"))
        self.assertTrue(any("duplicate cue number" in issue for issue in result))

    def test_invalid_time_order(self):
        result = audit(GOOD.replace("00:00:01,000 --> 00:00:02,000", "00:00:02,000 --> 00:00:02,000"))
        self.assertTrue(any("end time must be after" in issue for issue in result))

    def test_bad_minute_field(self):
        result = audit(GOOD.replace("00:00:01,000", "00:61:01,000"))
        self.assertTrue(any("out of range" in issue for issue in result))


if __name__ == "__main__":
    unittest.main()
