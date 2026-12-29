

import sublime
import sublime_plugin


class SampleListener(sublime_plugin.EventListener):

    def __init__(self):
        super().__init__()
        self.start_selections = {}

    def on_text_command(self, view, command, args):
        if command == "paste_and_indent":
            self.start_selections[view.id()] = [
                (region.begin(), region.end()) for region in view.sel()
            ]

    def on_post_text_command(self, view, command, args):
        if command != "paste_and_indent":
            return

        original = self.start_selections.pop(view.id(), None)
        selections = view.sel()
        if not original or len(original) != len(selections):
            return

        regions = []
        offset = 0
        for (start, end), selection in zip(original, selections):
            regions.append(sublime.Region(start + offset, selection.end()))
            # Each caret already includes the net change of all preceding edits.
            offset = selection.end() - end

        selections.clear()
        for region in regions:
            selections.add(region)
