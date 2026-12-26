import json
from types import SimpleNamespace

import pytest

from app.core.config import settings
from app.core.errors import ServiceUnavailable
from app.services import queue
from app.workers.runner import process_item, recover_processing


class FakeRedis:
    def __init__(self):
        self.pending = []
        self.processing = []
        self.dead = []

    def rpush(self, key, raw):
        if key == "mw:tasks":
            self.pending.append(raw)
        elif key == "mw:tasks:processing":
            self.processing.append(raw)
        elif key == "mw:tasks:dead":
            self.dead.append(raw)
        return len(self.pending)

    def lrem(self, key, count, raw):
        if key == "mw:tasks:processing":
            if raw in self.processing:
                self.processing.remove(raw)
                return 1
        return 0

    def rpoplpush(self, source, destination):
        if source == "mw:tasks:processing" and self.processing:
            raw = self.processing.pop()
            self.pending.append(raw)
            return raw
        return None


def test_enqueue_has_task_identity_and_zero_attempts(monkeypatch):
    monkeypatch.setattr(settings, "redis_url", "redis://queue-test")
    client = FakeRedis()
    monkeypatch.setattr("redis.Redis.from_url", lambda _url: client)

    queue.enqueue("deliver_notification", {"notification_id": "notification-1"})

    assert len(client.pending) == 1
    message = json.loads(client.pending[0])
    assert message["task"] == "deliver_notification"
    assert message["payload"] == {"notification_id": "notification-1"}
    assert message["attempts"] == 0
    assert len(message["task_id"]) >= 20
    assert isinstance(message["enqueued_at"], int)


def test_failed_worker_retries_then_moves_to_dead_letter(monkeypatch):
    monkeypatch.setattr(settings, "queue_max_attempts", 3)
    client = FakeRedis()
    monkeypatch.setattr("app.workers.runner._run_task", lambda _task, _payload: (_ for _ in ()).throw(RuntimeError("network failure")))

    raw = json.dumps({"task": "deliver_webhook", "payload": {}, "attempts": 0, "task_id": "task-1"})
    client.processing.append(raw)
    assert process_item(client, raw) is False
    assert len(client.pending) == 1
    retry = json.loads(client.pending[0])
    assert retry["attempts"] == 1
    assert retry["last_error"] == "network failure"

    client.processing.append(json.dumps({"task": "deliver_webhook", "payload": {}, "attempts": 2, "task_id": "task-1"}))
    final_raw = json.dumps({"task": "deliver_webhook", "payload": {}, "attempts": 2, "task_id": "task-1"})
    assert process_item(client, final_raw) is False
    assert len(client.dead) == 1
    dead = json.loads(client.dead[0])
    assert dead["attempts"] == 3


def test_successful_worker_acknowledges_and_removes_processing(monkeypatch):
    client = FakeRedis()
    monkeypatch.setattr("app.workers.runner._run_task", lambda _task, _payload: None)
    raw = json.dumps({"task": "deliver_notification", "payload": {}, "attempts": 0, "task_id": "task-2"})
    client.processing.append(raw)

    assert process_item(client, raw) is True
    assert client.processing == []
    assert client.pending == []
    assert client.dead == []


def test_worker_restart_recovers_processing_items():
    client = FakeRedis()
    client.processing.extend([
        json.dumps({"task": "deliver_notification", "payload": {}, "task_id": "task-3"}),
        json.dumps({"task": "deliver_notification", "payload": {}, "task_id": "task-4"}),
    ])

    assert recover_processing(client) == 2
    assert client.processing == []
    assert len(client.pending) == 2


def test_production_queue_enqueue_fails_closed_when_redis_is_down(monkeypatch):
    monkeypatch.setattr(settings, "redis_url", "redis://queue-test")
    monkeypatch.setattr(settings, "environment", "production")

    class DownRedis:
        def rpush(self, *_args):
            raise ConnectionError("redis unavailable")

    monkeypatch.setattr("redis.Redis.from_url", lambda _url: DownRedis())
    with pytest.raises(ServiceUnavailable, match="queue is unavailable"):
        queue.enqueue("deliver_notification", {"notification_id": "notification-1"})
