"""Redis-backed background worker.

Run with: python -m app.workers.runner
"""
import json
import logging
import time

from app.core.config import settings
from app.core.logging import configure_logging
from app.services.queue import _run_task

logger = logging.getLogger(__name__)

PENDING_QUEUE = "mw:tasks"
PROCESSING_QUEUE = "mw:tasks:processing"
DEAD_LETTER_QUEUE = "mw:tasks:dead"


def recover_processing(client) -> int:
    recovered = 0
    while True:
        raw = client.rpoplpush(PROCESSING_QUEUE, PENDING_QUEUE)
        if not raw:
            break
        recovered += 1
    return recovered


def process_item(client, raw: bytes) -> bool:
    try:
        message = json.loads(raw)
        attempts = int(message.get("attempts", 0))
    except Exception as exc:
        client.lrem(PROCESSING_QUEUE, 1, raw)
        client.rpush(DEAD_LETTER_QUEUE, json.dumps({
            "raw": raw.decode(errors="replace") if isinstance(raw, bytes) else str(raw),
            "attempts": 1,
            "last_error": str(exc),
        }))
        logger.error("Discarded malformed queue item to dead letter")
        return False
    try:
        _run_task(message["task"], message.get("payload", {}))
    except Exception as exc:
        attempts += 1
        message["attempts"] = attempts
        message["last_error"] = str(exc)
        client.lrem(PROCESSING_QUEUE, 1, raw)
        if attempts < max(1, settings.queue_max_attempts):
            client.rpush(PENDING_QUEUE, json.dumps(message))
        else:
            client.rpush(DEAD_LETTER_QUEUE, json.dumps(message))
        logger.exception("Worker task failed task_id=%s attempts=%s", message.get("task_id"), attempts)
        return False
    client.lrem(PROCESSING_QUEUE, 1, raw)
    return True


def main() -> None:
    configure_logging()
    if not settings.redis_url:
        raise SystemExit("REDIS_URL is required to run the worker")
    import redis

    client = redis.Redis.from_url(
        settings.redis_url,
        socket_connect_timeout=2,
        socket_timeout=10,
    )
    logger.info("MinuteWay worker listening on %s", PENDING_QUEUE)
    recovered = recover_processing(client)
    if recovered:
        logger.warning("Recovered %s interrupted queue items", recovered)
    while True:
        try:
            raw = client.brpoplpush(PENDING_QUEUE, PROCESSING_QUEUE, timeout=5)
            if not raw:
                time.sleep(0.2)
                continue
            process_item(client, raw)
        except redis.exceptions.RedisError:
            logger.exception("Redis queue connection failed; retrying")
            time.sleep(1)
        except Exception:
            logger.exception("Worker failed to parse or acknowledge queue item")


if __name__ == "__main__":
    main()
