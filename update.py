#!/usr/bin/env python3
"""每日更新 docs/cn.m3u：保留现有条目 + 从公开源补充新频道 + 统一分组排序

设计取舍：
- 不做「删死链」。GitHub Actions 的出口 IP 不在中国大陆，央视和大量地方台从
  境外探测会误判为死链，删了反而会把好源删掉。这里只做「补充 + 去重 + 排序」。
- 现有条目永远排在前面，新抓到的同名频道不会覆盖你已在用的地址。

用法:
    python3 update.py                 # 更新 docs/cn.m3u
    python3 update.py -o /tmp/x.m3u   # 输出到别处，先验证
    python3 update.py --no-fetch      # 只整理现有文件，不联网
"""
import argparse
import re
import ssl
import urllib.request
from collections import Counter

SOURCES = [
    "https://cdn.jsdelivr.net/gh/vbskycn/iptv@master/tv/iptv4.m3u",
    "https://cdn.jsdelivr.net/gh/iptv-org/iptv@master/streams/cn.m3u",
]
DEFAULT_OUT = "docs/cn.m3u"
EPG = "http://epg.51zmt.top:8000/e.xml"
UA = ("Mozilla/5.0 (Linux; Android 11) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/120.0 Mobile Safari/537.36")
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

ORDER = ["央视频道", "卫视频道", "港澳台", "体育频道", "电影频道",
         "少儿频道", "地方频道", "其他"]
SUFFIX = ("综合", "财经", "综艺", "中文国际", "体育赛事", "体育", "电影", "电视剧",
          "纪录", "科教", "戏曲", "社会与法", "新闻", "少儿", "音乐", "农业农村",
          "国防军事", "军事农业")


def norm(name):
    n = name.upper()
    n = re.sub(r"[-_\s]", "", n)
    n = re.sub(r"\(.*?\)|（.*?）|\[.*?\]", "", n)
    n = re.sub(r"(超清|高清|标清|蓝光|HD|SD|FHD|4K|8K)$", "", n)
    m = re.match(r"^(?:CCTV|中央)(\d+)(\+)?(.+)?$", n)
    if m:
        num, plus, tail = m.group(1), m.group(2) or "", (m.group(3) or "")
        if tail in ("", "频道") or tail in SUFFIX:
            return f"CCTV{num}{plus}"
        if tail in ("AMERICA", "美国"):
            return f"CCTV{num}{plus}美洲"
        if tail in ("EUROPE", "欧洲"):
            return f"CCTV{num}{plus}欧洲"
        return f"CCTV{num}{plus}{tail}"
    n = n.replace("CCTV4AMERICA", "CCTV4美洲").replace("CCTV4EUROPE", "CCTV4欧洲")
    if n.startswith("CGTN"):
        if "DOCUMENTARY" in n or "外语纪录" in n or "记录" in n:
            return "CGTN纪录"
        n = n.replace("英语", "").replace("西语", "西班牙语").replace("阿语", "阿拉伯语")
        for en, zh in (("SPANISH", "西班牙语"), ("ARABIC", "阿拉伯语"),
                       ("FRENCH", "法语"), ("RUSSIAN", "俄语"), ("ENGLISH", "")):
            n = n.replace(en, zh)
    return n


def classify(name):
    n = norm(name)
    if re.match(r"^CCTV|^CGTN", n):
        return "央视频道"
    if "卫视" in name:
        return "卫视频道"
    if re.search(r"凤凰|香港|澳门|台湾|TVB|翡翠|明珠|中天|东森|三立|民视|台视|华视|中视|港台", name):
        return "港澳台"
    if re.search(r"体育|足球|篮球|NBA|英超|赛事", name):
        return "体育频道"
    if re.search(r"CHC|电影|影院|剧场|影迷", name):
        return "电影频道"
    if re.search(r"少儿|卡通|动漫|儿童|动画", name):
        return "少儿频道"
    return "地方频道"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30, context=ctx) as r:
        return r.read().decode("utf-8", "replace")


def parse_m3u(text):
    ext = None
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("#EXTINF"):
            ext = s
        elif s and not s.startswith("#") and ext:
            name = ext.split(",", 1)[-1].strip() if "," in ext else ""
            yield name, s
            ext = None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--output", default=DEFAULT_OUT)
    ap.add_argument("--no-fetch", action="store_true")
    ap.add_argument("--include-local", action="store_true",
                    help="连公开源里的地方台也一并收录（默认跳过，避免清单被县市级台刷屏）")
    args = ap.parse_args()

    rows, seen = [], set()

    # 1) 现有清单优先，遥控器里的顺序和地址保持不变
    try:
        for name, url in parse_m3u(open(args.output, encoding="utf-8").read()):
            k = norm(name)
            if k and k not in seen:
                seen.add(k)
                rows.append((name, url))
        print(f"[INFO] 现有 {len(rows)} 条")
    except FileNotFoundError:
        print("[INFO] 现有清单不存在，从零开始")

    # 2) 补充公开源里的新频道
    if not args.no_fetch:
        added = 0
        for src in SOURCES:
            try:
                text = fetch(src)
            except Exception as e:
                print(f"[WARN] 拉取失败 {src}: {e}")
                continue
            n = 0
            for name, url in parse_m3u(text):
                k = norm(name)
                if not k or k in seen or not url.startswith(("http://", "https://")):
                    continue
                if not args.include_local and classify(name) == "地方频道":
                    continue
                seen.add(k)
                rows.append((name, url))
                n += 1
            added += n
            print(f"[INFO] {src} 新增 {n} 条")
        print(f"[INFO] 共补充 {added} 条")

    def cctv_no(n):
        m = re.search(r"CCTV(\d+)", norm(n))
        return int(m.group(1)) if m else 99

    def key(r):
        g = classify(r[0])
        return (ORDER.index(g) if g in ORDER else 99,
                cctv_no(r[0]) if g == "央视频道" else 0,
                r[0])

    rows.sort(key=key)

    with open(args.output, "w", encoding="utf-8") as f:
        f.write(f'#EXTM3U x-tvg-url="{EPG}"\n')
        for name, url in rows:
            f.write(f'#EXTINF:-1 tvg-name="{name}" group-title="{classify(name)}",{name}\n{url}\n')

    c = Counter(classify(n) for n, _ in rows)
    print(f"[DONE] 输出 {len(rows)} 个频道 -> {args.output}")
    for g in ORDER:
        if c[g]:
            print(f"        {g}: {c[g]}")


if __name__ == "__main__":
    main()
