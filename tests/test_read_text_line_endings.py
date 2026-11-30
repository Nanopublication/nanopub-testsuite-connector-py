"""Tests that ``TestSuiteEntry.read_text`` returns file content exactly as stored, whatever its line endings."""

from __future__ import annotations

from pathlib import Path

import pytest

from nanopub_testsuite_connector import TestSuiteEntry, TestSuiteSubfolder

LINE_ENDING_SAMPLES = {
    "lf": "@prefix ex: <http://example.org/> .\nex:s ex:p ex:o .\n",
    "crlf": "@prefix ex: <http://example.org/> .\r\nex:s ex:p ex:o .\r\n",
    "lone_cr": "@prefix ex: <http://example.org/> .\rex:s ex:p ex:o .\r",
    "mixed": "@prefix ex: <http://example.org/> .\r\nex:s ex:p ex:o .\nex:s ex:p ex:o2 .\r",
    "crlf_inside_literal": '@prefix ex: <http://example.org/> .\nex:s ex:p """first line\r\nsecond line""" .\n',
    "cr_inside_literal": '@prefix ex: <http://example.org/> .\nex:s ex:p """first line\rsecond line""" .\n',
    "no_trailing_newline": "@prefix ex: <http://example.org/> .\r\nex:s ex:p ex:o .",
    "unicode_line_breaks": '@prefix ex: <http://example.org/> .\nex:s ex:p "a b c\u0085d\u000be\u000cf" .\n',
}


def make_entry(directory: Path, name: str, content: str) -> TestSuiteEntry:
    """Write content as raw UTF-8 bytes and wrap the file in a test suite entry.

    Args:
        directory: The directory to write the file into.
        name: The base name of the file.
        content: The exact text content of the file.

    Returns:
        A valid plain test suite entry for the written file.
    """
    path = directory / f"{name}.trig"
    path.write_bytes(content.encode("utf-8"))
    return TestSuiteEntry(name=path.name, path=path, subfolder=TestSuiteSubfolder.PLAIN, valid=True)


class TestReadTextLineEndings:
    @pytest.mark.parametrize(("name", "content"), LINE_ENDING_SAMPLES.items(), ids=LINE_ENDING_SAMPLES.keys())
    def test_read_text_returns_content_unchanged(self, tmp_path: Path, name: str, content: str) -> None:
        """``read_text`` must not translate line endings, as signed nanopubs hash their exact content."""
        entry = make_entry(tmp_path, name, content)
        assert entry.read_text() == content

    @pytest.mark.parametrize(("name", "content"), LINE_ENDING_SAMPLES.items(), ids=LINE_ENDING_SAMPLES.keys())
    def test_read_text_matches_read_bytes(self, tmp_path: Path, name: str, content: str) -> None:
        """``read_text`` must return the decoded bytes returned by ``read_bytes``."""
        entry = make_entry(tmp_path, name, content)
        assert entry.read_text() == entry.read_bytes().decode("utf-8")

    def test_read_text_keeps_carriage_return_count(self, tmp_path: Path) -> None:
        """Every carriage return of the file must survive ``read_text``."""
        content = LINE_ENDING_SAMPLES["mixed"]
        entry = make_entry(tmp_path, "mixed", content)
        assert entry.read_text().count("\r") == content.count("\r")
