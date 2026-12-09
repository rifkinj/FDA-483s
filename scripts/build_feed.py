#!/usr/bin/env python3

import html
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import format_datetime
from datetime import datetime, timezone
from pathlib import Path


SOURCE_URL = (
    "https://www.fda.gov/about-fda/contact-fda/"
    "stay-informed/rss-feeds/ora-foia-electronic-reading-room/rss.xml"
)
READING_ROOM_URL = (
    "https://www.fda.gov/about-fda/office-inspections-and-investigations/"
    "oii-foia-electronic-reading-room"
)
OUTPUT_PATH = Path(__file__).resolve().parents[1] / "docs" / "feed.xml"


def fetch_source(url: str) -> bytes:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "FDA-483s RSS generator (https://github.com/rifkinj/FDA-483s)"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        if response.status != 200:
            raise RuntimeError(f"FDA returned HTTP {response.status}")
        return response.read()


def text(element: ET.Element | None, tag: str) -> str:
    child = element.find(tag) if element is not None else None
    return (child.text or "").strip() if child is not None else ""


def build_feed(source: bytes) -> bytes:
    source_root = ET.fromstring(source)
    source_channel = source_root.find("channel")
    if source_channel is None:
        raise RuntimeError("Upstream RSS feed has no channel")

    rss = ET.Element("rss", {"version": "2.0"})
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = "OII FOIA Electronic Reading Room"
    ET.SubElement(channel, "link").text = READING_ROOM_URL
    ET.SubElement(channel, "description").text = (
        "Selected FDA inspection and related records posted in the OII FOIA "
        "Electronic Reading Room."
    )
    ET.SubElement(channel, "language").text = "en"
    ET.SubElement(channel, "lastBuildDate").text = format_datetime(
        datetime.now(timezone.utc), usegmt=True
    )

    count = 0
    for source_item in source_channel.findall("item"):
        title = text(source_item, "title")
        link = text(source_item, "link")
        if not title or not link:
            continue

        link = link.replace("http://www.fda.gov/", "https://www.fda.gov/", 1)
        guid = text(source_item, "guid") or link
        guid = guid.replace("http://www.fda.gov/", "https://www.fda.gov/", 1)
        description = text(source_item, "description")
        pub_date = text(source_item, "pubDate")

        item = ET.SubElement(channel, "item")
        ET.SubElement(item, "title").text = html.unescape(title)
        ET.SubElement(item, "link").text = link
        ET.SubElement(item, "guid", {"isPermaLink": "true"}).text = guid
        ET.SubElement(item, "pubDate").text = pub_date
        ET.SubElement(item, "description").text = html.unescape(description)
        count += 1

    if count == 0:
        raise RuntimeError("Upstream RSS feed contained no usable items")

    ET.indent(rss, space="  ")
    return ET.tostring(rss, encoding="utf-8", xml_declaration=True)


def main() -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    feed = build_feed(fetch_source(SOURCE_URL))
    OUTPUT_PATH.write_bytes(feed)
    print(f"Wrote {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
