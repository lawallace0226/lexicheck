#!/usr/bin/env python3
"""Fetch latest English learning YouTube videos via public RSS feeds (zero API keys)."""
import datetime
import json
import re
import urllib.request
import xml.etree.ElementTree as ET

CHANNELS = [
    {"id": "UCsooa4yRKGN_zEE8iknghZA", "name": "TED-Ed", "cat": "science", "catLabel": "科学脑力"},
    {"id": "UCsXVk37bltHxD1rDPwtNM8Q", "name": "Kurzgesagt – In a Nutshell", "cat": "science", "catLabel": "硬核科普"},
    {"id": "UCAuUUnT6oDeKwE6v1NGQxug", "name": "TED", "cat": "comm", "catLabel": "演讲沟通"},
    {"id": "UCLXo7UDZvByw2ixzpQCufnA", "name": "Vox", "cat": "tech", "catLabel": "科技文化"},
]

STOP_WORDS = {
    "the","and","for","that","with","this","from","have","they","will","would","there","their","what","about","which",
    "when","make","like","time","just","know","take","people","into","year","your","good","some","could","them","other",
    "than","then","look","only","come","over","think","also","back","after","work","first","well","even","want","because",
    "these","give","most","very","much","more","many","been","being","were","doing","done","going","where","while","should",
    "through","before","between","under","never","always","often","really","actually","something","anything","everything",
    "subscribe","channel","youtube","patreon","instagram","twitter","facebook","newsletter","website","podcast","merch",
    "support","watching","videos","video","follow","links","sources","reading","copyright","description","episode"
}

NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "yt": "http://www.youtube.com/xml/schemas/2015",
    "media": "http://search.yahoo.com/mrss/",
}

CLAUSE_RE = re.compile(r"\b(although|though|whereas|while|because|which|whose|despite|however|therefore|whether|unless)\b", re.I)
SUFFIX_RE = re.compile(r"(tion|sion|ment|ity|ous|ive|able|ible|ize|ise|ology|ance|ence)$", re.I)


def clean_desc(raw: str) -> str:
    lines = []
    for line in (raw or "").splitlines():
        s = line.strip()
        if not s:
            continue
        if any(k in s.lower() for k in ["http://", "https://", "subscribe", "patreon", "twitter", "instagram", "facebook", "discord", "merch", "follow us", "sources"]):
            continue
        lines.append(s)
    text = " ".join(lines)
    text = re.sub(r"#\w+", "", text)
    return re.sub(r"\s+", " ", text).strip()


def extract_sentences_and_vocab(text: str):
    raw_sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.strip()) > 30]
    scored = []
    for s in raw_sents:
        words = s.split()
        if len(words) < 12 or len(words) > 55:
            continue
        clauses = sorted({c.lower() for c in CLAUSE_RE.findall(s)})
        score = len(words) + len(clauses) * 6 + (3 if "," in s else 0)
        scored.append((score, s, len(words), clauses))
    scored.sort(key=lambda x: x[0], reverse=True)

    sentences = []
    for _, s, wc, clauses in scored[:2]:
        note = f"自动提取长难句（{wc} 词）"
        if clauses:
            note += "，含核心连接/从句词：" + " / ".join(clauses) + "。建议先抓主谓主干再跟读。"
        else:
            note += "，信息密度较高，建议分段影子跟读。"
        sentences.append({"en": s, "note": note})

    if not sentences and text:
        sentences.append({"en": text[:200], "note": "视频简介精读片段，可点击朗读跟读。"})

    freq = {}
    for w in re.findall(r"\b[a-zA-Z]{7,}\b", text):
        lw = w.lower()
        if lw in STOP_WORDS:
            continue
        if lw not in freq:
            freq[lw] = {"word": lw, "score": len(lw) + (4 if SUFFIX_RE.search(lw) else 0), "count": 0}
        freq[lw]["count"] += 1

    vocab = [
        {"word": item["word"], "meaning": "自动提取高阶词（点击 + 闪卡 可存入复习）"}
        for item in sorted(freq.values(), key=lambda x: (x["score"], x["count"]), reverse=True)[:6]
    ]
    return sentences, vocab


def fetch_channel(ch):
    url = f"https://www.youtube.com/feeds/videos.xml?channel_id={ch['id']}"
    req = urllib.request.Request(url, headers={"User-Agent": "LexiCheckBot/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        xml_data = resp.read()
    root = ET.fromstring(xml_data)
    items = []
    for entry in root.findall("atom:entry", NS)[:4]:
        vid_el = entry.find("yt:videoId", NS)
        title_el = entry.find("atom:title", NS)
        desc_el = entry.find("media:group/media:description", NS)
        if vid_el is None or title_el is None:
            continue
        vid = (vid_el.text or "").strip()
        title = (title_el.text or "").strip()
        if not vid or "#shorts" in title.lower():
            continue
        desc = clean_desc(desc_el.text if desc_el is not None else "")
        sentences, vocab = extract_sentences_and_vocab(desc)
        items.append({
            "id": vid,
            "cat": ch["cat"],
            "catLabel": ch["catLabel"],
            "duration": "自动同步",
            "channel": ch["name"],
            "title": title,
            "url": f"https://www.youtube.com/watch?v={vid}",
            "sentences": sentences,
            "vocab": vocab,
        })
    return items


def main():
    collected = []
    seen = set()
    for ch in CHANNELS:
        try:
            for item in fetch_channel(ch):
                if item["id"] not in seen:
                    seen.add(item["id"])
                    collected.append(item)
        except Exception as exc:
            print(f"WARN: failed {ch['name']}: {exc}")

    if not collected:
        print("No videos fetched; keeping existing videos.json")
        return

    payload = {
        "updatedAt": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "videos": collected[:20],
    }
    with open("videos.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"Updated videos.json with {len(payload['videos'])} videos.")


if __name__ == "__main__":
    main()
