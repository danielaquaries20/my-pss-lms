import time
from collections import defaultdict
from django.core.cache import cache
from ninja.throttling import BaseThrottle


class SimpleRateThrottle(BaseThrottle):
    rate = "10/m"
    _local_history = defaultdict(list)

    def __init__(self, rate: str | None = None):
        if rate:
            self.rate = rate
        num, period = self.rate.split("/")
        self.num_requests = int(num)
        unit = period[0].lower()
        self.duration = {"s": 1, "m": 60, "h": 3600, "d": 86400}[unit]
        self.wait_seconds = 0

    def get_ident(self, request):
        xff = request.META.get("HTTP_X_FORWARDED_FOR")
        if xff:
            return xff.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR", "127.0.0.1")

    def allow_request(self, request):
        now = time.time()
        ident = self.get_ident(request)
        cache_key = f"throttle_simplelms_{ident}"

        history = cache.get(cache_key)
        if history is None:
            history = self._local_history[cache_key]

        # Hapus catatan request yang sudah lebih dari 60 detik
        history = [ts for ts in history if ts > now - self.duration]

        if len(history) >= self.num_requests:
            self.wait_seconds = int(self.duration - (now - history[0])) + 1
            self._local_history[cache_key] = history
            cache.set(cache_key, history, self.duration)
            return False

        history.append(now)
        self._local_history[cache_key] = history
        cache.set(cache_key, history, self.duration)
        return True

    def wait(self):
        return self.wait_seconds
