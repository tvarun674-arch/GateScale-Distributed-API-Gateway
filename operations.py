"""Traffic routing|Dispatch batch|Send requests to two local replicas. Each client starts with ten tokens and recovers one per second. A failed replica pauses for five seconds."""
from collections import Counter
from gateway import Gateway

DEFAULTS = dict(client="storefront", requests="12", offline="none")


def replica(name):
    def handle(offline):
        if offline in (name, "both"):
            raise TimeoutError()
        return name
    return handle


gateway = Gateway([replica("east"), replica("west")])


def execute(client, requests, offline):
    if offline not in ("none", "east", "west", "both") or not 1 <= int(requests) <= 100:
        raise ValueError("Use none, east, west or both and 1–100 requests")
    rows = [gateway.dispatch(client, offline) for _ in range(int(requests))]
    return dict(outcomes=Counter(message for _, message in rows),
                status_codes=[code for code, _ in rows])
