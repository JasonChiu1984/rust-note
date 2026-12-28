from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit
import sys


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.seen = set()

    def handle_starttag(self, tag, attrs):
        href = dict(attrs).get("href")
        if tag != "a" or not href:
            return
        try:
            url = urlsplit(urljoin("https://example.org/", href))
            origin = (url.scheme, url.hostname, 443 if url.port is None else url.port)
        except ValueError:
            return
        if origin != ("https", "example.org", 443) or url.username is not None:
            return
        if url.path.startswith("/articles/") and url.path not in self.seen:
            self.seen.add(url.path)
            print(url.path)


parser = Links()
parser.feed(sys.stdin.read())
parser.close()
