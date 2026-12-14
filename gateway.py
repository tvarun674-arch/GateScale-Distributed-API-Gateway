"""Dispatch requests across upstream handlers with per-client token buckets, round-robin selection and temporary removal of failing handlers."""

from threading import Lock
from time import monotonic


class Gateway:
    def __init__(self, handlers, burst=10, rate=1, cooldown=5, clock=monotonic):
        if not handlers or min(burst, rate, cooldown) <= 0:
            raise ValueError("Invalid configuration")
        self.handlers = tuple(handlers)
        self.burst, self.rate = burst, rate
        self.cooldown, self.clock = cooldown, clock
        self.clients, self.blocked = {}, {}
        self.lock = Lock()
        self.cursor = 0

    def dispatch(self, client, payload):
        with self.lock:
            now = self.clock()
            tokens, last = self.clients.get(client, (self.burst, now))
            tokens = min(self.burst, tokens + (now - last) * self.rate)
            if tokens < 1:
                return 429, "Rate limited"
            self.clients[client] = (tokens - 1, now)
            for _ in self.handlers:
                i = self.cursor
                self.cursor = (i + 1) % len(self.handlers)
                if self.blocked.get(i, now) <= now:
                    break
            else:
                return 503, "No available upstream"
        try:
            return 200, self.handlers[i](payload)
        except OSError:
            with self.lock:
                self.blocked[i] = self.clock() + self.cooldown
            return 502, "Upstream failed"
