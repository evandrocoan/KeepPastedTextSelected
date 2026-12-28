import sys
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch


class Region:
    def __init__(self, a, b):
        self.a, self.b = a, b

    def begin(self):
        return min(self.a, self.b)

    def end(self):
        return max(self.a, self.b)


class Selection(list):
    add = list.append


with patch.dict(sys.modules, sublime=SimpleNamespace(Region=Region),
                sublime_plugin=SimpleNamespace(EventListener=object)):
    from keep_pasted_text_selected import SampleListener


class PasteTests(unittest.TestCase):
    def setUp(self):
        self.listener = SampleListener()

    def start(self, *ranges):
        view = Mock()
        view.sel.return_value = Selection(Region(a, b) for a, b in ranges)
        self.listener.on_text_command(view, 'paste_and_indent', {})
        return view

    def finish(self, view, *ends):
        view.sel.return_value = Selection(Region(end, end) for end in ends)
        self.listener.on_post_text_command(view, 'paste_and_indent', {})
        return [(r.begin(), r.end()) for r in view.sel()]

    def test_replacements_with_different_lengths(self):
        view = self.start((5, 1), (8, 9), (14, 14))
        self.assertEqual(self.finish(view, 3, 11, 19), [(1, 3), (6, 11), (16, 19)])

    def test_multiple_carets(self):
        view = self.start((1, 1), (4, 4))
        self.assertEqual(self.finish(view, 3, 9), [(1, 3), (6, 9)])

    def test_interleaved_views(self):
        first = self.start((2, 2))
        second = self.start((5, 5))
        self.assertEqual(self.finish(first, 6), [(2, 6)])
        self.assertEqual(self.finish(second, 8), [(5, 8)])

    def test_changed_caret_count_leaves_selection_alone(self):
        view = self.start((1, 1))
        self.assertEqual(self.finish(view, 2, 5), [(2, 2), (5, 5)])
        self.assertEqual(self.finish(view, 7), [(7, 7)])
