import unittest

from pepper_scraper import Deal, parse_deals


HTML = """
<article data-t="thread">
  <img class="thread-image" src="https://example.test/image-small.jpg"
       srcset="https://example.test/image-small.jpg 1x, https://example.test/image-large.jpg 2x">
  <button class="cept-vote-temp"><span>321°</span></button>
  <a data-t="threadLink" title="Testowa okazja" href="https://example.test/deal">link</a>
  <span class="thread-price">19,99 zł</span>
</article>
<article data-t="thread">
  <a data-t="threadLink" title="Darmowa rzecz" href="/promocje/free">link</a>
  <button class="cept-vote-temp"><span>250°</span></button>
</article>
"""


class ParseDealsTest(unittest.TestCase):
    def test_parses_and_limits_deals(self) -> None:
        self.assertEqual(
            parse_deals(HTML, limit=1),
            [
                Deal(
                    "Testowa okazja",
                    "https://example.test/deal",
                    "321°",
                    "19,99 zł",
                    "https://example.test/image-large.jpg",
                )
            ],
        )

    def test_price_is_optional(self) -> None:
        self.assertEqual(parse_deals(HTML)[1].price, "")

    def test_makes_relative_url_absolute(self) -> None:
        self.assertEqual(parse_deals(HTML)[1].url, "https://www.pepper.pl/promocje/free")

    def test_reads_title_from_link_text(self) -> None:
        html = """<article data-t="thread">
          <a href="/promocje/x-1" data-t="threadLink"> Gra <b>A</b> &amp; B </a>
          <span class="thread-price">10 zł</span>
        </article>"""
        self.assertEqual(
            parse_deals(html),
            [Deal("Gra A & B", "https://www.pepper.pl/promocje/x-1", price="10 zł")],
        )

    def test_builds_url_from_id_when_link_has_no_href(self) -> None:
        html = '<article id="thread_123" data-t="thread"><a data-t="threadLink">Kupon</a></article>'
        self.assertEqual(
            parse_deals(html), [Deal("Kupon", "https://www.pepper.pl/promocje/oferta-123")]
        )

    def test_skips_deal_without_href_and_id(self) -> None:
        html = '<article data-t="thread"><a data-t="threadLink">Kupon</a></article>'
        self.assertEqual(parse_deals(html), [])

    def test_reads_image_url(self) -> None:
        self.assertEqual(parse_deals(HTML)[0].image_url, "https://example.test/image-large.jpg")


if __name__ == "__main__":
    unittest.main()
