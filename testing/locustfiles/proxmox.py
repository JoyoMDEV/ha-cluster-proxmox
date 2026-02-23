import time
import random
import logging
import gevent
import os
from locust import User, task, between, events
from locust.exception import StopUser
from common.auth import enhanceConnection

prox = enhanceConnection()
TEST_START_TIME = None

@events.test_start.add_listener
def _on_test_start_proxmox_control(environment, **kwargs):
    global TEST_START_TIME
    TEST_START_TIME = time.time()

    ProxmoxControlUser._stop_job_started = False
    ProxmoxControlUser._last_progress_log_bucket = None
    ProxmoxControlUser._chaos_job_started = False
    ProxmoxControlUser._chaos_executed = False
    ProxmoxControlUser._chaos_job_greenlet = None


class ProxmoxControlUser(User):
    _last_progress_log_bucket = None
    _stop_job_started = False

    execute_at_s: int | None = None

    # Ensures chaos runs only once per test run.
    _chaos_job_started = False
    _chaos_executed = False
    _chaos_job_greenlet = None

    container_groups = {
        "workers": [
            {"container_id": "151", "node_name": "pve2", "task_name": "stop_worker_151"},
            {"container_id": "152", "node_name": "pve3", "task_name": "stop_worker_152"},
        ],
        "webapps": [
            {"container_id": "131", "node_name": "pve1", "task_name": "stop_webapp_131"},
            {"container_id": "132", "node_name": "pve2", "task_name": "stop_webapp_132"},
        ],
        "databases": [
            {"container_id": "161", "node_name": "pve1", "task_name": "stop_postgres_161"},
            {"container_id": "162", "node_name": "pve2", "task_name": "stop_postgres_162"},
            {"container_id": "163", "node_name": "pve3", "task_name": "stop_postgres_163"},
        ],
        "queues": [
            {"container_id": "141", "node_name": "pve1", "task_name": "stop_queue_141"},
            {"container_id": "142", "node_name": "pve2", "task_name": "stop_queue_142"},
        ],
    }

    def record_proxmox_call(self, name, func, **kwargs):
        """
        Wraps a proxmoxer call so it shows up in Locust stats.
        """
        start_time = time.time()
        try:
            result = func(**kwargs)
            total_ms = (time.time() - start_time) * 1000

            events.request.fire(
                request_type="proxmox",
                name=name,
                response_time=total_ms,
                response_length=0,
                exception=None,
            )
            return result
        except Exception as e:
            total_ms = (time.time() - start_time) * 1000
            events.request.fire(
                request_type="proxmox",
                name=name,
                response_time=total_ms,
                response_length=0,
                exception=e,
            )

    @staticmethod
    def _env(name: str, default: str | None = None) -> str | None:
        v = os.getenv(name)
        if v is not None and v != "":
            return v
        return default

    @classmethod
    def schedule_chaos_job(cls) -> None:
        """Schedule exactly one chaos action for this test run."""
        chaos_enabled = str(cls._env("CHAOS_ENABLED", "1")).strip().lower() not in {"0", "false", "no"}
        if not chaos_enabled:
            return

        if cls.execute_at_s is None:
            return

        if cls._chaos_job_started:
            return

        cls._chaos_job_started = True
        cls._chaos_job_greenlet = gevent.spawn(cls._chaos_worker)

    @classmethod
    def _chaos_worker(cls) -> None:
        base = TEST_START_TIME if TEST_START_TIME is not None else time.time()
        target_ts = base + float(cls.execute_at_s or 0)

        remaining = int(max(0, target_ts - time.time()))
        last_bucket = None
        while remaining > 0:
            bucket = remaining // 30
            if bucket != last_bucket:
                last_bucket = bucket
                logging.info("[chaos] will execute in %s seconds", remaining)
            sleep_for = min(30, remaining)
            gevent.sleep(sleep_for)
            remaining = int(max(0, target_ts - time.time()))

        if cls._chaos_executed:
            return
        cls._chaos_executed = True

        groups = getattr(cls, "container_groups", {}) or {}
        candidates = []
        for gname, items in groups.items():
            for it in (items or []):
                cfg = dict(it)
                cfg["group_name"] = gname
                candidates.append(cfg)

        if not candidates:
            logging.warning("[chaos] no container candidates configured; skipping")
            return

        cfg = random.choice(candidates)
        action = str(cls._env("CHAOS_ACTION", "stop")).strip().lower()
        logging.info(
            "[chaos] executing action=%s on group=%s id=%s node=%s",
            action,
            cfg.get("group_name"),
            cfg.get("container_id"),
            cfg.get("node_name"),
        )

        def do_call():
            lxc = prox.nodes(cfg["node_name"]).lxc(cfg["container_id"]).status
            if action == "reboot":
                return lxc.reboot.post()
            return lxc.stop.post()

        # Fire a locust request event so it shows up in stats.
        start_time = time.time()
        exc = None
        try:
            do_call()
        except Exception as e:
            exc = e
            raise
        finally:
            total_ms = (time.time() - start_time) * 1000
            events.request.fire(
                request_type="proxmox",
                name=f"chaos_{action}_container",
                response_time=total_ms,
                response_length=0,
                exception=exc,
            )

    def stop_container_after_delay(self, *, container_id, node_name, wait_seconds, task_name):
        remaining = int(wait_seconds)
        last_bucket = None

        while remaining > 0:
            bucket = remaining // 30
            if bucket != last_bucket:
                last_bucket = bucket
                logging.info(
                    "[%s] will execute in %s seconds",
                    task_name,
                    remaining,
                )

            sleep_for = min(30, remaining)
            gevent.sleep(sleep_for)
            remaining -= sleep_for

        def reboot():
            return (
                prox.nodes(node_name)
                .lxc(container_id)
                .status.reboot.post()
            )

        self.record_proxmox_call(
            name="reboot_container",
            func=reboot,
        )
        return

    def stop_containers_sequentially(self, container_groups):
        groups = {name: list(items) for name, items in container_groups.items() if items}

        group_order = list(groups.keys())
        random.shuffle(group_order)

        for group_name in group_order:
            items = groups.get(group_name, [])
            if not items:
                continue

            random.shuffle(items)

            logging.info(
                "Selected container group to stop: type=%s count=%s",
                group_name,
                len(items),
            )

            while items:
                cfg = items.pop()

                logging.info(
                    "Selected container to stop: type=%s id=%s node=%s",
                    group_name,
                    cfg["container_id"],
                    cfg["node_name"],
                )

                self.stop_container_after_delay(
                    container_id=cfg["container_id"],
                    node_name=cfg["node_name"],
                    wait_seconds=cfg["wait_seconds"],
                    task_name=cfg["task_name"],
                )

    @task
    def stop_workers(self):
        ProxmoxControlUser.schedule_chaos_job()
        raise StopUser()