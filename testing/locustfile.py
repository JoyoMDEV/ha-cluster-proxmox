import os
from typing import Any, Dict, List

from locust import LoadTestShape, events

from dotenv import load_dotenv
load_dotenv()

from locustfiles.website import WebUser
from locustfiles.proxmox import ProxmoxControlUser

_SELECTED_PROFILE: str | None = None
_STAGES_CACHE: Dict[str, List[Dict[str, Any]]] = {}


@events.init.add_listener
def _(environment, **kwargs):
    global _SELECTED_PROFILE
    opts = getattr(environment, "parsed_options", None)
    _SELECTED_PROFILE = getattr(opts, "hvs_profile", None) if opts is not None else None


@events.init_command_line_parser.add_listener
def _(parser):
    parser.add_argument(
        "--hvs-profile",
        type=str,
        env_var="PROFILE",
        default="all",
        choices=["all", "smoke", "baseline", "steady", "stress", "spike", "soak"],
        help="Select load profile (also configurable in the Web UI)",
    )


@events.test_start.add_listener
def _on_test_start(environment, **kwargs):
    global _SELECTED_PROFILE

    opts = getattr(environment, "parsed_options", None)
    profile = getattr(opts, "hvs_profile", None) if opts is not None else None
    profile = str(profile if profile else _env("PROFILE", "all")).strip().lower()

    _SELECTED_PROFILE = profile

    _STAGES_CACHE.clear()

    builder = StagesShape()
    stages = builder._build_stages(profile)

    _STAGES_CACHE[profile] = stages

    ProxmoxControlUser.schedule_chaos_job()


def _env(name: str, default: str | None = None) -> str | None:
    v = os.getenv(name)
    if v is not None and v != "":
        return v
    return default


def _env_int(name: str, default: int) -> int:
    raw = _env(name)
    if raw is None or raw == "":
        return default
    try:
        return int(raw)
    except ValueError:
        return default


class StagesShape(LoadTestShape):

    def __init__(self) -> None:
        super().__init__()
        self._built = False
        self.stages: List[Dict[str, Any]] = []

    def _selected_profile(self) -> str:
        value = _SELECTED_PROFILE if _SELECTED_PROFILE else _env("PROFILE", "all")
        return str(value).strip().lower()

    def _build_stages(self, profile: str) -> List[Dict[str, Any]]:
        stages: List[Dict[str, Any]] = []
        t = 0

        def add(duration_s: int, users: int, spawn_rate: int) -> None:
            nonlocal t
            t += int(duration_s)
            stages.append(
                {
                    "duration": t,
                    "users": int(users),
                    "spawn_rate": int(spawn_rate),
                    "user_classes": [WebUser],
                }
            )

        def configure_chaos_after_build(total_duration_s: int) -> None:
            """Schedule chaos stop near the end of the test (highest load stage)."""
            chaos_enabled = str(_env("CHAOS_ENABLED", "1")).strip().lower() not in {"0", "false", "no"}
            if not chaos_enabled:
                ProxmoxControlUser.execute_at_s = None
                return

            chaos_offset_s = _env_int("CHAOS_OFFSET_S", 30)
            execute_at = max(int(total_duration_s) - int(chaos_offset_s), 0)
            ProxmoxControlUser.execute_at_s = int(execute_at)

        # --- single-profile runs ---
        if profile == "smoke":
            smoke_users = _env_int("SMOKE_USERS", 10)
            smoke_duration_s = _env_int("SMOKE_DURATION_S", 10 * 60)
            smoke_spawn_rate = _env_int("SMOKE_SPAWN_RATE", 10)
            add(smoke_duration_s, smoke_users, smoke_spawn_rate)
            configure_chaos_after_build(t)
            return stages

        if profile == "baseline":
            baseline_users = _env_int("BASELINE_USERS", 25)
            baseline_duration_s = _env_int("BASELINE_DURATION_S", 15 * 60)
            baseline_spawn_rate = _env_int("BASELINE_SPAWN_RATE", 10)
            add(baseline_duration_s, baseline_users, baseline_spawn_rate)
            configure_chaos_after_build(t)
            return stages

        if profile in {"steady", "steady-state", "steadystate", "slo"}:
            steady_users = _env_int("STEADY_USERS", 100)
            steady_duration_s = _env_int("STEADY_DURATION_S", 30 * 60)
            steady_spawn_rate = _env_int("STEADY_SPAWN_RATE", 10)
            add(steady_duration_s, steady_users, steady_spawn_rate)
            configure_chaos_after_build(t)
            return stages

        if profile in {"stress", "capacity", "capacity-find", "capacityfind"}:
            start_users = _env_int("STRESS_START_USERS", 100)
            step_users = _env_int("STRESS_STEP_USERS", 25)
            step_duration_s = _env_int("STRESS_STEP_DURATION_S", 5 * 60)
            max_users = _env_int("STRESS_MAX_USERS", 300)
            spawn_rate = _env_int("STRESS_SPAWN_RATE", 10)

            # First step at start_users, then ramp in +step_users increments.
            users = start_users
            add(step_duration_s, users, spawn_rate)
            users += step_users
            while users <= max_users:
                add(step_duration_s, users, spawn_rate)
                users += step_users
            configure_chaos_after_build(t)
            return stages

        if profile == "spike":
            start_users = _env_int("SPIKE_START_USERS", 50)
            target_users = _env_int("SPIKE_TARGET_USERS", 200)
            ramp_s = _env_int("SPIKE_RAMP_S", 30)
            hold_s = _env_int("SPIKE_HOLD_S", 10 * 60)

            # Ensure we are at start_users quickly, then jump to target in ramp_s.
            add(ramp_s, start_users, max(1, start_users))
            spike_spawn_rate = max(1, int((target_users - start_users) / max(1, ramp_s)))
            add(hold_s, target_users, spike_spawn_rate)
            configure_chaos_after_build(t)
            return stages

        if profile == "soak":
            soak_users = _env_int("SOAK_USERS", 100)
            soak_duration_s = _env_int("SOAK_DURATION_S", 2 * 60 * 60)
            soak_spawn_rate = _env_int("SOAK_SPAWN_RATE", 10)
            add(soak_duration_s, soak_users, soak_spawn_rate)
            configure_chaos_after_build(t)
            return stages

        # --- default: run the full sequence ---
        # smoke
        smoke_users = _env_int("SMOKE_USERS", 10)
        smoke_duration_s = _env_int("SMOKE_DURATION_S", 10 * 60)
        smoke_spawn_rate = _env_int("SMOKE_SPAWN_RATE", 10)
        add(smoke_duration_s, smoke_users, smoke_spawn_rate)

        # baseline
        baseline_users = _env_int("BASELINE_USERS", 25)
        baseline_duration_s = _env_int("BASELINE_DURATION_S", 15 * 60)
        baseline_spawn_rate = _env_int("BASELINE_SPAWN_RATE", 10)
        add(baseline_duration_s, baseline_users, baseline_spawn_rate)

        # steady-state
        steady_users = _env_int("STEADY_USERS", 100)
        steady_duration_s = _env_int("STEADY_DURATION_S", 30 * 60)
        steady_spawn_rate = _env_int("STEADY_SPAWN_RATE", 10)
        add(steady_duration_s, steady_users, steady_spawn_rate)

        # stress ramp
        start_users = _env_int("STRESS_START_USERS", 100)
        step_users = _env_int("STRESS_STEP_USERS", 25)
        step_duration_s = _env_int("STRESS_STEP_DURATION_S", 5 * 60)
        max_users = _env_int("STRESS_MAX_USERS", 300)
        spawn_rate = _env_int("STRESS_SPAWN_RATE", 10)

        users = start_users + step_users
        while users <= max_users:
            add(step_duration_s, users, spawn_rate)
            users += step_users

        # spike
        start_users_spike = _env_int("SPIKE_START_USERS", 50)
        target_users_spike = _env_int("SPIKE_TARGET_USERS", 200)
        ramp_s = _env_int("SPIKE_RAMP_S", 30)
        hold_s = _env_int("SPIKE_HOLD_S", 10 * 60)

        add(ramp_s, start_users_spike, max(1, start_users_spike))
        spike_spawn_rate = max(1, int((target_users_spike - start_users_spike) / max(1, ramp_s)))
        add(hold_s, target_users_spike, spike_spawn_rate)

        # soak
        soak_users = _env_int("SOAK_USERS", 100)
        soak_duration_s = _env_int("SOAK_DURATION_S", 2 * 60 * 60)
        soak_spawn_rate = _env_int("SOAK_SPAWN_RATE", 10)
        add(soak_duration_s, soak_users, soak_spawn_rate)

        configure_chaos_after_build(t)
        return stages

    def tick(self):
        run_time = self.get_run_time()

        if not self._built:
            profile = self._selected_profile()
            cached = _STAGES_CACHE.get(profile)
            self.stages = cached if cached is not None else self._build_stages(profile)
            self._built = True

        for stage in self.stages:
            if run_time < stage["duration"]:
                return (stage["users"], stage["spawn_rate"], stage["user_classes"])

        return None
