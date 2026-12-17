#!/usr/bin/env python3
"""Download the requested MediaFire archive to the runner with bounded size."""
import html.parser
import sys
import urllib.error
import urllib.parse
import urllib.request

PAGE = 'https://www.mediafire.com/file/wpqys0d8n6qsth0/Ravenfield-SteamRIP.com.rar/file'
MAX_BYTES = 8 * 1024**3


class DownloadLink(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.url = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'a' and attrs.get('id') == 'downloadButton':
            self.url = attrs.get('href')


def mediafire_url(url):
    parsed = urllib.parse.urlsplit(url)
    host = (parsed.hostname or '').lower()
    return parsed.scheme == 'https' and (host == 'mediafire.com' or host.endswith('.mediafire.com'))


class SafeRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not mediafire_url(newurl):
            raise ValueError('Redirect outside MediaFire blocked')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def main():
    if len(sys.argv) != 2:
        raise SystemExit('Usage: download_mediafire.py OUTPUT.rar')
    opener = urllib.request.build_opener(SafeRedirect())
    opener.addheaders = [('User-Agent', 'Mozilla/5.0')]
    try:
        with opener.open(PAGE, timeout=60) as response:
            page = response.read(2 * 1024 * 1024).decode('utf-8', 'replace')
    except urllib.error.HTTPError as exc:
        raise SystemExit('MediaFire page request failed: HTTP {}'.format(exc.code))
    parser = DownloadLink()
    parser.feed(page)
    url = urllib.parse.urljoin(PAGE, parser.url or '')
    if not parser.url or not mediafire_url(url):
        raise SystemExit('No supported MediaFire download link found. The page may require an interactive download.')
    print('Download link found; downloading archive (8 GiB maximum).', flush=True)
    try:
        response = opener.open(url, timeout=120)
    except urllib.error.HTTPError as exc:
        raise SystemExit('MediaFire file request failed: HTTP {}'.format(exc.code))
    with response, open(sys.argv[1], 'wb') as out:
        content_type = response.headers.get('Content-Type', '')
        if 'text/html' in content_type.lower():
            raise SystemExit('MediaFire returned HTML instead of an archive.')
        length = response.headers.get('Content-Length')
        if length and int(length) > MAX_BYTES:
            raise SystemExit('Archive exceeds the 8 GiB limit.')
        total = 0
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            total += len(chunk)
            if total > MAX_BYTES:
                raise SystemExit('Archive exceeds the 8 GiB limit.')
            out.write(chunk)
    print('Downloaded {} bytes.'.format(total))


if __name__ == '__main__':
    main()
