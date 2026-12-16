import unittest

from power_map.source_links import source_link
from power_map.obsidian_export import _source_link as obsidian_source_link
from power_map.queries import _source_link as query_source_link


class EvidenceSourceLinkTests(unittest.TestCase):
    def check_links(self, url, locator, expected):
        for render in (source_link, obsidian_source_link, query_source_link):
            with self.subTest(renderer=render.__module__):
                self.assertEqual(render(url, locator), expected)

    def test_explicit_pdf_page_takes_precedence_over_printed_page(self):
        self.check_links("https://example.test/report.pdf", "Table 4.1, printed p.158 / PDF p.165; Jarrod Ball", "https://example.test/report.pdf#page=165")
        self.check_links("https://example.test/report.pdf#old", "Printed page 7; PDF page 10", "https://example.test/report.pdf#page=10")

    def test_printed_only_locator_does_not_invent_a_pdf_page(self):
        self.check_links("https://example.test/report.pdf", "Reappointments, printed p.7", "https://example.test/report.pdf")
        self.check_links("https://example.test/report.pdf#appendix", "Printed pages 22-23", "https://example.test/report.pdf#appendix")

    def test_existing_unqualified_pdf_page_links_still_work(self):
        self.check_links("https://example.test/report.pdf", "page 4, paragraph 2", "https://example.test/report.pdf#page=4")
        self.check_links("https://example.test/report.pdf", "p. 12", "https://example.test/report.pdf#page=12")

    def test_html_and_unlocated_sources_keep_the_original_link(self):
        self.check_links("https://example.test/report#section", "PDF page 4", "https://example.test/report#section")
        self.check_links("https://example.test/report.pdf", "Appendix B: Membership", "https://example.test/report.pdf")

    def test_invalid_zero_page_is_not_emitted(self):
        self.check_links("https://example.test/report.pdf", "PDF page 0", "https://example.test/report.pdf")


if __name__ == "__main__":
    unittest.main()
