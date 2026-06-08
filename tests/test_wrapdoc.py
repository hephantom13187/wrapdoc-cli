import unittest

from wrapdoc import WrapError, count_lines_over, wrap_paragraph, wrap_text


class WrapParagraphTests(unittest.TestCase):
    def test_short_line_is_untouched(self):
        self.assertEqual(wrap_paragraph('tiny note', 20), ['tiny note'])

    def test_breaks_on_word_boundaries(self):
        text = 'alpha beta gamma delta epsilon'
        self.assertEqual(wrap_paragraph(text, 12), ['alpha beta', 'gamma delta', 'epsilon'])

    def test_long_word_sits_alone(self):
        self.assertEqual(wrap_paragraph('see supercalifragilistic now', 10), ['see', 'supercalifragilistic', 'now'])

    def test_blank_paragraph_gives_no_lines(self):
        self.assertEqual(wrap_paragraph('   ', 10), [])

    def test_zero_width_is_rejected(self):
        with self.assertRaises(WrapError):
            wrap_paragraph('text', 0)


class WrapTextTests(unittest.TestCase):
    def test_prose_is_refilled(self):
        source = 'one two three four five six\n'
        self.assertEqual(wrap_text(source, 9).text, 'one two\nthree\nfour five\nsix\n')

    def test_fenced_block_survives(self):
        source = '```\nkeep this line exactly as it is\n```\n'
        self.assertEqual(wrap_text(source, 10).text, source)

    def test_indented_block_survives(self):
        source = '    if a:\n        b()\n'
        self.assertEqual(wrap_text(source, 10).text, source)

    def test_list_hanging_indent(self):
        source = '- alpha beta gamma delta\n'
        self.assertEqual(wrap_text(source, 16).text, '- alpha beta\n  gamma delta\n')

    def test_heading_is_not_joined_with_body(self):
        source = '# Title\ntext that is long enough to wrap here\n'
        self.assertEqual(wrap_text(source, 20).text, '# Title\ntext that is long\nenough to wrap here\n')

    def test_changed_flag_tracks_edits(self):
        self.assertFalse(wrap_text('short\n', 40).changed)
        self.assertTrue(wrap_text('a b c d\n', 3).changed)

    def test_count_lines_over_skips_code(self):
        source = '```\nlong code line that is wide\n```\nshort\n'
        self.assertEqual(count_lines_over(source, 10), 0)


if __name__ == '__main__':
    unittest.main()
