# FDA-483s

This repository publishes an RSS feed for the FDA OII FOIA Electronic Reading Room.

- Reading room: https://www.fda.gov/about-fda/office-inspections-and-investigations/oii-foia-electronic-reading-room
- Generated feed: [feed.xml](docs/feed.xml) ([direct link](https://raw.githubusercontent.com/rifkinj/FDA-483s/main/docs/feed.xml))
- Upstream source: https://www.fda.gov/about-fda/contact-fda/stay-informed/rss-feeds/ora-foia-electronic-reading-room/rss.xml

The feed is refreshed daily by GitHub Actions. To build it locally:

```sh
python3 scripts/build_feed.py
```