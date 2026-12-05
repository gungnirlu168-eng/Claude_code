"""Import the Buffett class lecture thread into KB/lectures. Network access goes through fetch_page."""
import argparse
import datetime
import glob
import html
import os
import re
import sys
import time
import urllib.error
import urllib.parse
from html.parser import HTMLParser

sys.dont_write_bytecode = True
import fetch_page  # noqa: E402

THREAD_URL = "https://stocks.ddns.net/Forum/374/" + urllib.parse.quote("巴菲特班講稿") + ".aspx"
AUTHOR = "mikeon88"
LECTURE_COUNT = 21
DELAY_SECONDS = 1.0
KB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "KB")
VOID_TAGS = {"br", "img", "hr", "input", "meta", "link", "source", "wbr", "col"}
BLOCK_TAGS = {"p", "div", "tr", "table", "ul", "ol", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote"}


def download(url):
    time.sleep(DELAY_SECONDS)
    return fetch_page.fetch_typed(url)


def image_url(src):
    """Return the https URL for a forum-hosted attachment, or None for anything else."""
    parts = urllib.parse.urlsplit(urllib.parse.urljoin(THREAD_URL, src))
    if parts.hostname not in fetch_page.ALLOWED_HOSTS or not parts.path.startswith("/Files/"):
        return None
    return urllib.parse.urlunsplit(("https", parts.netloc, urllib.parse.quote(parts.path, safe="/%"), "", ""))


class PostConverter(HTMLParser):
    """Convert the inner HTML of one post body to Markdown; stop at its closing div."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.images = []
        self.depth = 0
        self.skip = 0
        self.done = False

    def handle_starttag(self, tag, attrs):
        if self.done:
            return
        attrs = dict(attrs)
        if tag == "div":
            self.depth += 1
        if tag in ("script", "style"):
            self.skip += 1
        elif tag == "br" or tag in BLOCK_TAGS:
            self.parts.append("\n")
        elif tag == "li":
            self.parts.append("\n- ")
        elif tag in ("td", "th"):
            self.parts.append(" | ")
        elif tag == "sup":
            self.parts.append("^")
        elif tag == "img" and attrs.get("src"):
            url = image_url(attrs["src"])
            if url:
                self.images.append(url)
                self.parts.append(f"\n\x00{url}\x00\n")
            elif not attrs["src"].startswith("data:"):
                self.parts.append(f" [外部圖片,未下載: {attrs['src']}] ")
        elif tag == "iframe" and attrs.get("src"):
            self.parts.append(f"\n[嵌入內容: {attrs['src']}]\n")
        elif tag == "a" and attrs.get("href", "").startswith("http"):
            self.parts.append(f" <{attrs['href'].replace(' ', '%20')}> ")

    def handle_endtag(self, tag):
        if self.done or tag in VOID_TAGS:
            return
        if tag in ("script", "style") and self.skip:
            self.skip -= 1
        elif tag in BLOCK_TAGS:
            self.parts.append("\n")
        if tag == "div":
            if self.depth == 0:
                self.done = True
            else:
                self.depth -= 1

    def handle_data(self, data):
        if not self.done and not self.skip:
            self.parts.append(re.sub(r"\s+", " ", data.replace("\x00", "")))

    def markdown(self):
        lines = [line.strip() for line in "".join(self.parts).split("\n")]
        return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def parse_posts(page):
    """Return {comment id: post dict} for every reply card on a page."""
    page = re.sub(r"(?s)<(script|style)\b.*?</\1>", "", page)
    cards = list(re.finditer(r"id=['\"]reply(\d+)['\"]", page))
    posts = {}
    for index, card in enumerate(cards):
        end = cards[index + 1].start() if index + 1 < len(cards) else len(page)
        chunk = page[card.end():end]
        author = re.search(r"_lnkName\"[^>]*>([^<]*)<", chunk)
        date = re.search(r"data-utc=['\"]([^'\"]+)['\"]", chunk)
        body = re.search(r"<div[^>]*class=\"[^\"]*post-body[^\"]*\"[^>]*>", chunk)
        if not (author and body):
            raise fetch_page.Rejected(f"unexpected page structure in reply {card.group(1)}")
        converter = PostConverter()
        converter.feed(chunk[body.end():])
        converter.close()
        posts[int(card.group(1))] = {
            "author": html.unescape(author.group(1)).strip(),
            "date": date.group(1) if date else "",
            "text": converter.markdown(),
            "images": converter.images,
        }
    return posts


def parse_toc(page):
    """Return {lecture number: (first comment id, title)} from the Chinese table of contents."""
    toc = {}
    for goto, label in re.findall(r"(?s)<a\b[^>]*href=\"[^\"]*\?goto=(\d+)\"[^>]*>(.*?)</a>", page):
        label = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", label)).replace("​", "").split())
        match = re.match(r"講稿\s*(\d+)\s*/\s*21\s*[:：]?\s*(.+)", label)
        if match:
            toc.setdefault(int(match.group(1)), (int(goto), match.group(2).strip()))
    return toc


def fetch_thread(raw_dir):
    """Fetch every page reachable from the table of contents."""
    def get(url):
        _, body, charset, _ = download(url)
        stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        with open(os.path.join(raw_dir, f"thread_{stamp}.html"), "xb") as raw:
            raw.write(body)
        return body.decode(charset, errors="replace")

    first = get(THREAD_URL)
    toc = parse_toc(first)
    if sorted(toc) != list(range(1, LECTURE_COUNT + 1)):
        raise fetch_page.Rejected(f"table of contents incomplete: {sorted(toc)}")
    posts = parse_posts(first)
    pages = [sorted(posts)]
    for number in sorted(toc):
        goto = toc[number][0]
        # A goto page already seen is skipped, unless it is the final lecture (its tail may continue).
        if goto in posts and number != LECTURE_COUNT:
            continue
        found = parse_posts(get(f"{THREAD_URL}?goto={goto}"))
        if goto not in found:
            raise fetch_page.Rejected(f"post {goto} missing from its own page")
        if sorted(found) not in pages:
            pages.append(sorted(found))
        posts.update(found)
    return toc, posts, sorted(pages)


def save_images(urls, image_dir, failures):
    """Download each image once; keep files that already exist. Return {url: file name}."""
    names = {}
    for count, url in enumerate(urls, 1):
        stem = re.sub(r"[^A-Za-z0-9_-]", "_", os.path.splitext(url.rsplit("/", 1)[1])[0])[:80]
        existing = glob.glob(os.path.join(image_dir, stem + ".*"))
        if existing:
            names[url] = os.path.basename(existing[0])
            continue
        try:
            _, body, _, content_type = download(url)
            extension = fetch_page.image_extension(content_type, body)
            if not extension:
                raise fetch_page.Rejected(f"not an image: {content_type}")
            with open(os.path.join(image_dir, stem + extension), "xb") as out_file:
                out_file.write(body)
            names[url] = stem + extension
        except (fetch_page.Rejected, OSError, ValueError) as error:
            failures.append(f"{url} -> {error}")
        if count % 50 == 0:
            print(f"images: {count}/{len(urls)}", flush=True)
    return names


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--raw-dir", required=True, help="existing scratchpad directory for raw pages")
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    lecture_dir = os.path.abspath(os.path.join(KB_DIR, "lectures"))
    # Images are temporary working files: gitignored, deleted once their content is transcribed.
    image_dir = os.path.abspath(os.path.join(KB_DIR, os.pardir, ".dev", "tmp", "lecture-images"))
    index_path = os.path.abspath(os.path.join(KB_DIR, "INDEX.md"))
    try:
        if not (os.path.isdir(args.raw_dir) and os.path.isdir(lecture_dir)):
            raise fetch_page.Rejected("--raw-dir and KB/lectures must already exist")
        os.makedirs(image_dir, exist_ok=True)
        if glob.glob(os.path.join(lecture_dir, "*.md")) or os.path.exists(index_path):
            raise fetch_page.Rejected("lecture files or INDEX.md already exist; nothing was overwritten")
        toc, posts, pages = fetch_thread(args.raw_dir)
        starts = [toc[n][0] for n in range(1, LECTURE_COUNT + 1)]
        if starts != sorted(starts):
            raise fetch_page.Rejected(f"lecture start ids are not ascending: {starts}")
        lectures = {}
        for number, start in enumerate(starts, 1):
            end = starts[number] if number < LECTURE_COUNT else float("inf")
            lectures[number] = [i for i in sorted(posts) if start <= i < end and posts[i]["author"] == AUTHOR]
        wanted = list(dict.fromkeys(u for ids in lectures.values() for i in ids for u in posts[i]["images"]))
        print(f"pages: {len(pages)}, posts: {len(posts)}, images: {len(wanted)}", flush=True)
        failures = []
        names = save_images(wanted, image_dir, failures)

        def render(url_match):
            url = url_match.group(1)
            if url not in names:
                return f"[圖片下載失敗: {url}]"
            return f"![{names[url]}](../../.dev/tmp/lecture-images/{names[url]})\n原圖:{url}"

        today = datetime.date.today().isoformat()
        entries = []
        for number, ids in lectures.items():
            goto, title = toc[number]
            safe_title = re.sub(r'[\\/:*?"<>|\s]+', "_", title)
            file_name = f"{number:02d}_{safe_title}.md"
            sections = [
                f"## 貼文 {i}({posts[i]['date']})\n\n" + re.sub("\x00([^\x00]+)\x00", render, posts[i]["text"])
                for i in ids
            ]
            head = (f"# 講稿 {number}/21 {title}\n\n- 來源:{THREAD_URL}?goto={goto}\n- 作者:{AUTHOR}\n"
                    f"- 抓取日期:{today}\n- 狀態:原文匯入\n\n---\n\n")
            with open(os.path.join(lecture_dir, file_name), "x", encoding="utf-8", newline="\n") as out_file:
                out_file.write(head + "\n\n".join(sections) + "\n")
            entries.append(f"- [講稿 {number}/21 {title}](lectures/{file_name}) — {len(ids)} 則貼文({today})")
        with open(os.path.join(KB_DIR, "INDEX.template.md"), encoding="utf-8") as template:
            index = template.read().replace("## 講稿\n", "## 講稿\n\n" + "\n".join(entries) + "\n")
        with open(index_path, "x", encoding="utf-8", newline="\n") as out_file:
            out_file.write(index)
    except fetch_page.Rejected as error:
        print(f"REJECTED: {error}", file=sys.stderr)
        return 2
    except (OSError, LookupError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    for ids in pages:
        print(f"page: {ids[0]}..{ids[-1]} ({len(ids)} posts)")
    for number, ids in lectures.items():
        print(f"lecture {number:02d}: ids {ids[0] if ids else '-'}..{ids[-1] if ids else '-'} ({len(ids)})")
    others = [f"{i}:{p['author']}" for i, p in sorted(posts.items()) if p["author"] != AUTHOR]
    print(f"skipped posts by other authors: {len(others)} {others}")
    print(f"images saved: {len(names)}/{len(wanted)}; failures: {len(failures)}")
    for failure in failures:
        print(f"  FAILED {failure}")
    return 3 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
