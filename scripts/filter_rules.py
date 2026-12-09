import urllib.request

UA = "Mozilla/5.0 (compatible; Mihomo-Rule-Builder/1.0)"

BASE_URL = "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/refs/heads/meta/geo/geosite/geolocation-!cn.list"
EXCLUDE_URLS = [
    "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/refs/heads/meta/geo/geosite/category-ai-!cn.list",
    "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/refs/heads/meta/geo/geosite/gfw.list",
    "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/refs/heads/meta/geo/geosite/telegram.list",
    "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/refs/heads/meta/geo/geosite/github.list",
    "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/refs/heads/meta/geo/geosite/youtube.list",
    "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/refs/heads/meta/geo/geosite/instagram.list",
    "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/refs/heads/meta/geo/geosite/facebook.list",
    "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/refs/heads/meta/geo/geosite/tiktok.list",
    "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/refs/heads/meta/geo/geosite/twitter.list",
    "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/refs/heads/meta/geo/geosite/google.list",
]


def fetch_lines(url: str) -> list[str]:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as resp:
        text = resp.read().decode("utf-8")
    return [line.strip() for line in text.splitlines() if line.strip() and not line.strip().startswith("#")]


def main() -> None:
    base_lines = fetch_lines(BASE_URL)
    exclude_exact: set[str] = set()
    exclude_suffix: set[str] = set()

    for url in EXCLUDE_URLS:
        for line in fetch_lines(url):
            if line.startswith("+."):
                exclude_suffix.add(line[2:])
            elif line.startswith("."):
                exclude_suffix.add(line[1:])
            else:
                exclude_exact.add(line)

    def is_excluded(line: str) -> bool:
        if line.startswith("+."):
            dom = line[2:]
            parts = dom.split(".")
            return any(".".join(parts[i:]) in exclude_suffix for i in range(len(parts)))
        dom = line[1:] if line.startswith(".") else line
        if dom in exclude_exact:
            return True
        parts = dom.split(".")
        return any(".".join(parts[i:]) in exclude_suffix for i in range(len(parts)))

    filtered = [line for line in base_lines if not is_excluded(line)]
    with open("geolocation-!cn-filtered.list", "w", encoding="utf-8") as f:
        f.write("\n".join(filtered) + "\n")
    print(f"Original: {len(base_lines)}, Filtered: {len(filtered)}")


if __name__ == "__main__":
    main()
