# Modified 2026 by TW16 Mahjong Env contributors (see MODIFICATIONS.md).
"""Prometheus metrics in the plain text exposition format (SPEC 12: monitoring).

Exposed at GET /metrics; set METRICS_TOKEN to require `Authorization: Bearer <token>`.
Hands per hour is `rate(tw16_hands_total[1h]) * 3600` on the Prometheus side.
"""

from __future__ import annotations

import logging
import os
import threading
import time
from typing import Any

log = logging.getLogger("tw16.metrics")


class Metrics:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.started = time.time()
        self.hands: dict[str, int] = {}
        self.matches = 0
        self.ws_open = 0

    def hand_finished(self, kind: str) -> None:
        with self._lock:
            self.hands[kind] = self.hands.get(kind, 0) + 1

    def match_finished(self) -> None:
        with self._lock:
            self.matches += 1

    def ws_connected(self) -> None:
        with self._lock:
            self.ws_open += 1

    def ws_disconnected(self) -> None:
        with self._lock:
            self.ws_open = max(0, self.ws_open - 1)


METRICS = Metrics()


def celery_queue_depth() -> int | None:
    """Pending tasks in the default Celery queue when the broker is Redis."""
    url = os.environ.get("CELERY_BROKER_URL", "")
    if not url.startswith(("redis://", "rediss://")):
        return None
    try:
        import redis

        return int(redis.Redis.from_url(url, socket_timeout=1).llen("celery"))
    except Exception:  # monitoring must never break the endpoint
        log.warning("could not read the Celery queue depth", exc_info=True)
        return None


def render(rooms: Any) -> str:
    m = METRICS
    lines = [
        "# HELP tw16_hands_total Finished hands by outcome.",
        "# TYPE tw16_hands_total counter",
    ]
    with m._lock:
        hands = dict(m.hands) or {"HU": 0}
        matches, ws_open = m.matches, m.ws_open
    lines += [f'tw16_hands_total{{kind="{k}"}} {v}' for k, v in sorted(hands.items())]
    live = list(getattr(rooms, "rooms", {}).values())
    in_game = sum(1 for r in live if getattr(r, "status", "") in ("IN_GAME", "ROUND_END"))
    lines += [
        "# HELP tw16_matches_total Finished matches.",
        "# TYPE tw16_matches_total counter",
        f"tw16_matches_total {matches}",
        "# HELP tw16_ws_connections Open game WebSocket connections.",
        "# TYPE tw16_ws_connections gauge",
        f"tw16_ws_connections {ws_open}",
        "# HELP tw16_rooms Rooms held by this instance, and how many are mid-game.",
        "# TYPE tw16_rooms gauge",
        f'tw16_rooms{{state="all"}} {len(live)}',
        f'tw16_rooms{{state="playing"}} {in_game}',
        "# HELP tw16_uptime_seconds Seconds since the process started.",
        "# TYPE tw16_uptime_seconds gauge",
        f"tw16_uptime_seconds {time.time() - m.started:.0f}",
    ]
    depth = celery_queue_depth()
    if depth is not None:
        lines += [
            "# HELP tw16_celery_queue_depth Tasks waiting in the Celery queue.",
            "# TYPE tw16_celery_queue_depth gauge",
            f"tw16_celery_queue_depth {depth}",
        ]
    return "\n".join(lines) + "\n"
