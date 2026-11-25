from ninja.throttling import AnonRateThrottle


class SimpleRateThrottle(AnonRateThrottle):
    rate = "20/m"  # Maksimal 20 request per menit
