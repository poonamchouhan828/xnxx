import time
import urllib.request
from bs4 import BeautifulSoup

BASE_DOMAIN = "https://xnxx.health"
MAX_PAGES = 10

CATEGORIES = [
    "/search/doctor",
    "/search/wife",
    "/search/indian",
    "/search/teen",
    "/search/big_cock",
    "/search/gangbang",
    "/search/cheating",
    "/search/latina",
    "/search/cuckold",
    "/search/exotic",
    "/search/stepdaughter",
    "/search/familial_relations",
]


def fetch_category_page(path, page):
    url = f"{BASE_DOMAIN}{path}/{page}"
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }

    items = []
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            html = response.read().decode("utf-8", errors="ignore")
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return items

    soup = BeautifulSoup(html, "html.parser")
    blocks = soup.find_all("div", class_="thumb-block")

    for block in blocks:
        link_tag = block.find("a", href=True)
        href = link_tag["href"] if link_tag else None
        if href and href.startswith("/"):
            href = BASE_DOMAIN + href

        title = None
        if link_tag and "title" in link_tag.attrs:
            title = link_tag["title"].strip()
        else:
            title_p = block.find("p")
            if title_p:
                title = title_p.text.strip()

        img_tag = block.find("img")
        img_src = img_tag.get("src") or img_tag.get("data-src") if img_tag else None

        if href and title:
            items.append({"title": title, "href": href, "img": img_src})

    return items


def main():
    m3u_lines = ["#EXTM3U"]
    seen_urls = set()
    total_videos = 0

    for page in range(1, MAX_PAGES + 1):
        for path in CATEGORIES:
            cat_name = path.split("/")[-1]
            print(f"Fetching Page {page} | {cat_name}: {BASE_DOMAIN}{path}/{page}")
            videos = fetch_category_page(path, page)

            for vid in videos:
                if vid["href"] in seen_urls:
                    continue
                seen_urls.add(vid["href"])

                logo_attr = f' tvg-logo="{vid["img"]}"' if vid["img"] else ""
                group_title = f"🔞18+ - P{page} - {cat_name}"
                m3u_lines.append(
                    f'#EXTINF:-1 group-title="{group_title}"{logo_attr}, {vid["title"]}'
                )
                m3u_lines.append(vid["href"])
                total_videos += 1

            time.sleep(1)

    with open("playlist.m3u", "w", encoding="utf-8") as f:
        f.write("\n".join(m3u_lines) + "\n")

    print(f"\nDone! Total {total_videos} unique videos saved to playlist.m3u")


if __name__ == "__main__":
    main()
