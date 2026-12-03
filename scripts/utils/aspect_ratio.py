import math

ASPECT_RATIOS = ["16:9", "3:2", "4:3", "1:1", "3:4", "2:3", "9:16"]
ASPECT_RATIOS_V0 = ["1:1", "4:3", "3:4", "16:9", "9:16"]
TALL_BUCKET = "<=1:2"
WIDE_BUCKET = ">=2:1"
TALL_LIMIT = 0.5
WIDE_LIMIT = 2.0

RESOLUTION_TIERS = {
    "256p": 256 * 256,
    "480p": 854 * 480,
    "720p": 1280 * 720,
    "s1024": 1024 * 1024,
    "1080p": 1920 * 1080,
    "s1536": 1536 * 1536,
    "1440p": 2560 * 1440,
    "s2048": 2048 * 2048,
    "2160p": 3840 * 2160,
    "s4096": 4096 * 4096,
}
RESOLUTION_LOWER_BOUNDS = {
    "lt_256p": 0,
    "256p": 59904,
    "480p": 399360,
    "720p": 897024,
    "s1024": 1027840,
    "1080p": 2030336,
    "s1536": 2312192,
    "1440p": 3625472,
    "s2048": 4139520,
    "2160p": 8213760,
    "s4096": 16441600,
}


def ratio_value(aspect_ratio: str) -> float:
    width, height = (int(x) for x in aspect_ratio.split(":"))
    return width / height


def ratio_edges(ratios: list[str] = ASPECT_RATIOS) -> list[tuple[str, float, float]]:
    ordered = sorted(ratios, key=ratio_value)
    values = [ratio_value(r) for r in ordered]
    edges = [math.sqrt(a * b) for a, b in zip(values, values[1:])]
    lows = [TALL_LIMIT] + edges
    highs = edges + [WIDE_LIMIT]
    return list(zip(ordered, lows, highs))


def aspect_ratio_bucket(width: int, height: int, ratios: list[str] = ASPECT_RATIOS) -> str:
    r = width / height
    if r <= TALL_LIMIT:
        return TALL_BUCKET
    if r >= WIDE_LIMIT:
        return WIDE_BUCKET
    return min(ratios, key=lambda target: abs(math.log(r / ratio_value(target))))


def resolution_tier(width: int, height: int) -> str:
    area = width * height
    fitting = [tier for tier, low in RESOLUTION_LOWER_BOUNDS.items() if area >= low]
    return max(fitting, key=RESOLUTION_LOWER_BOUNDS.__getitem__)


def size_text(size: tuple[int, int]) -> str:
    return f"{size[0]}x{size[1]}"


# tiers by area, largest to smallest (1:1 side):
# s4096 (4096) > 2160p (no sizes) > s2048 (2048) > 1440p (1920) > s1536 (1536)
# > 1080p (1440) > s1024 (1024) > 720p (960) > 480p (640) > 256p (256)
# aspect ratios in each tier are ordered by width / height, largest to smallest:
# 16:9 > 3:2 > 4:3 > 1:1 > 3:4 > 2:3 > 9:16
SIZE_BY_TIER = {
    "256p": {
        "16:9": (320, 192),
        "3:2": (320, 208),
        "4:3": (320, 256),
        "1:1": (256, 256),
        "3:4": (256, 320),
        "2:3": (208, 320),
        "9:16": (192, 320),
    },
    "480p": {
        "16:9": (832, 480),
        "3:2": (784, 528),
        "4:3": (736, 544),
        "1:1": (640, 640),
        "3:4": (544, 736),
        "2:3": (528, 784),
        "9:16": (480, 832),
    },
    "720p": {
        "16:9": (1280, 720),
        "3:2": (1168, 784),
        "4:3": (1104, 832),
        "1:1": (960, 960),
        "3:4": (832, 1104),
        "2:3": (784, 1168),
        "9:16": (720, 1280),
    },
    "s1024": {
        "16:9": (1376, 768),
        "3:2": (1248, 832),
        "4:3": (1200, 896),
        "1:1": (1024, 1024),
        "3:4": (896, 1200),
        "2:3": (832, 1248),
        "9:16": (768, 1376),
    },
    "1080p": {
        "16:9": (1920, 1088),
        "3:2": (1760, 1168),
        "4:3": (1664, 1248),
        "1:1": (1440, 1440),
        "3:4": (1248, 1664),
        "2:3": (1168, 1760),
        "9:16": (1088, 1920),
    },
    "s1536": {
        "16:9": (2048, 1152),
        "3:2": (1888, 1248),
        "4:3": (1760, 1344),
        "1:1": (1536, 1536),
        "3:4": (1344, 1760),
        "2:3": (1248, 1888),
        "9:16": (1152, 2048),
    },
    "1440p": {
        "16:9": (2560, 1440),
        "3:2": (2352, 1568),
        "4:3": (2208, 1664),
        "1:1": (1920, 1920),
        "3:4": (1664, 2208),
        "2:3": (1568, 2352),
        "9:16": (1440, 2560),
    },
    "s2048": {
        "16:9": (2752, 1536),
        "3:2": (2496, 1664),
        "4:3": (2400, 1792),
        "1:1": (2048, 2048),
        "3:4": (1792, 2400),
        "2:3": (1664, 2496),
        "9:16": (1536, 2752),
    },
    "s4096": {
        "16:9": (5504, 3072),
        "3:2": (4992, 3328),
        "4:3": (4800, 3584),
        "1:1": (4096, 4096),
        "3:4": (3584, 4800),
        "2:3": (3328, 4992),
        "9:16": (3072, 5504),
    },
}
SIZE_1K = SIZE_BY_TIER["s1024"]
SIZE_2K = SIZE_BY_TIER["s2048"]
SIZE_4K = SIZE_BY_TIER["s4096"]
