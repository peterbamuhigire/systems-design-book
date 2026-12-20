"""SK-30: a monthly cost sheet from requests, storage and egress.

Prices are round teaching assumptions dated 20 Dec 2026, not a provider's list.
Money is held as integers in micro-dollars (1 dollar = 1,000,000) so no float is used.
"""
MICRO = 1_000_000
# Assumed prices, in micro-dollars.
PRICE_PER_MILLION_REQUESTS = 400_000   # $0.40 per million requests
PRICE_PER_GB_MONTH_STORED = 20_000     # $0.02 per GB-month
PRICE_PER_GB_EGRESS = 80_000           # $0.08 per GB sent out

# A rural video service: 2,000 viewers, 30 videos each a month, 50 MB per video.
VIEWERS = 2_000
VIDEOS_PER_VIEWER = 30
MB_PER_VIDEO = 50
REQUESTS_PER_VIDEO = 20      # one request per segment
STORED_GB = 400


def monthly_bill(requests, stored_gb, egress_gb):
    """Return the three lines and the total, in micro-dollars."""
    lines = {
        "requests": requests * PRICE_PER_MILLION_REQUESTS // 1_000_000,
        "storage": stored_gb * PRICE_PER_GB_MONTH_STORED,
        "egress": egress_gb * PRICE_PER_GB_EGRESS,
    }
    lines["total"] = sum(lines.values())
    return lines


def video_service():
    views = VIEWERS * VIDEOS_PER_VIEWER
    requests = views * REQUESTS_PER_VIDEO
    egress_gb = views * MB_PER_VIDEO // 1000
    return monthly_bill(requests, STORED_GB, egress_gb)


def wrong_model():
    """Correct arithmetic, wrong model: egress priced on what is stored, not on what is watched."""
    views = VIEWERS * VIDEOS_PER_VIEWER
    return monthly_bill(views * REQUESTS_PER_VIDEO, STORED_GB, STORED_GB)


def dollars(micro):
    return f"${micro // MICRO:,}.{micro % MICRO // 10_000:02d}"


def main():
    good, bad = video_service(), wrong_model()
    for name in ("requests", "storage", "egress", "total"):
        print(f"{name:9s}{dollars(good[name]):>10s}")
    print(f"wrong model total {dollars(bad['total'])}; understated by {dollars(good['total'] - bad['total'])}")


if __name__ == "__main__":
    main()
