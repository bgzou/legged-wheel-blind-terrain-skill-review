#!/usr/bin/env python3
"""Window-level terrain curriculum: ROUND3 rules integrated by the ROUND4 reset adapter.

Why this file exists
--------------------
``as2w_rl/curriculum_window.py`` decides up/down **per completed episode** as soon as a cell has
seen ``total >= 128`` episodes; the "window" only exists for logging. That is the opposite of what
the design intended (and of what the task book asks for): one bad episode can demote a cell, and a
cell can promote 40 times inside one window.

This module keeps the same external surface (``record`` -> up/down masks + closed rows) but:
  * every decision is taken **once per closed window**,
  * the decision is based on *eligible* episodes only (commanded distance >= min_command_distance),
  * promotion needs either a real gain over the cell's best progress ratio or a decent success
    rate together with a decent progress ratio,
  * a single failed episode can never demote a cell; demotion needs the window median to collapse
    or the physical-failure rate to become dangerous,
  * at most one level per closed window, and the delta is applied to *all* envs of that cell on the
    next curriculum call (not just to the env that happened to finish last).

Thresholds are *defaults*, chosen from the recorded windows of the 4 completed M2 runs
(742 closed windows): progress-ratio p50 = 0.31-0.47 by terrain type, p90 = 0.42-0.69.
An absolute 0.75 bar would have promoted 0 of 742 windows, so promotion is **relative** here.
"""
from __future__ import annotations

import statistics as st
from dataclasses import asdict,dataclass, field
import numpy as np


@dataclass
class CellState:
    episodes: int = 0                  # eligible episodes in the open window
    excluded: int = 0                  # episodes with too little commanded distance
    excluded_physical_failures: int = 0
    successes: int = 0
    physical_failures: int = 0
    stalls: int = 0
    progress: list = field(default_factory=list)
    windows: int = 0
    best_progress: float = -1.0
    best_success: float = -1.0
    stagnant: int = 0
    frozen: bool = False


class CurriculumWindowV2:
    def __init__(self, shape, min_episodes=128, min_command_distance=1.5,
                 promote_gain=0.05, promote_success=0.30, promote_progress=0.50,
                 demote_ratio=0.5, demote_fail_rate=0.5, guard_fail_rate=0.25,
                 freeze_windows=3, max_step=1):
        rows, cols = shape
        self.shape=shape
        self.min_episodes = min_episodes
        self.min_command_distance = min_command_distance
        self.promote_gain = promote_gain
        self.promote_success = promote_success
        self.promote_progress = promote_progress
        self.demote_ratio = demote_ratio
        self.demote_fail_rate = demote_fail_rate
        self.guard_fail_rate = guard_fail_rate
        self.freeze_windows = freeze_windows
        self.max_step = max_step
        self.cell = {(lv, ty): CellState() for lv in range(rows) for ty in range(cols)}
        self.pending = {}                 # (level, type) -> +1 / -1, applied on the next call

    # ---- recording -------------------------------------------------------------
    def record(self, level, kind, success, progress, command_distance, physical_failure, stall=False):
        """Record one completed episode; returns (closed_rows, decisions)."""
        key = (int(level), int(kind))
        c = self.cell.setdefault(key, CellState())
        if command_distance < self.min_command_distance:
            c.excluded += 1
            c.excluded_physical_failures += int(bool(physical_failure))
            return [], []
        c.episodes += 1
        c.successes += int(bool(success))
        c.physical_failures += int(bool(physical_failure))
        c.stalls += int(bool(stall))
        c.progress.append(float(progress))
        if c.episodes < self.min_episodes:
            return [], []
        row, decision = self._close(key, c)
        return [row], ([decision] if decision else [])

    def _close(self, key, c):
        lv, ty = key
        n = c.episodes
        success_rate = c.successes / n
        fail_rate = c.physical_failures / n
        prog = st.median(c.progress)
        c.windows += 1

        # First closed window of a cell is a baseline only: it can never promote, because
        # "improvement" is undefined without a reference. It still logs and may guard on failures.
        if c.best_progress < 0:
            c.best_progress = prog
            c.best_success = success_rate
            c.stagnant = 0
            row = self._row(key, c, succ=success_rate, prog=prog, fail=fail_rate,
                            delta=0, reason="first_window_baseline")
            self._reset(c)
            return row, None

        improved = False
        reason = "no_change"
        delta = 0

        if fail_rate > self.demote_fail_rate:
            delta, reason = -1, "physical_failure_rate_above_demote"
        elif fail_rate > self.guard_fail_rate:
            delta, reason = 0, "hold_high_failure_rate"
        elif c.best_progress >= 0 and prog < self.demote_ratio * c.best_progress:
            delta, reason = -1, "progress_collapsed_vs_cell_best"
        elif prog >= c.best_progress + self.promote_gain:
            delta, reason = +1, "progress_gain"
            improved = True
        elif (success_rate >= self.promote_success and prog >= self.promote_progress):
            delta, reason = +1, "success_and_progress"
            improved = True
        else:
            improved = success_rate > c.best_success + 0.02 and prog >= 0.9 * max(c.best_progress, 1e-6)

        # Frozen cells keep collecting evidence. A real gain may unlock them; neither
        # direction can move while still frozen (the draft blocked gains forever).
        if c.frozen and not improved:
            delta, reason = 0, "frozen_hold_no_improvement"
        elif c.frozen and improved:
            c.frozen = False

        if delta == 0:
            c.stagnant = 0 if improved else c.stagnant + 1
            if c.stagnant >= self.freeze_windows and not c.frozen:
                c.frozen = True
                reason = "freeze_no_improvement"
        else:
            c.stagnant = 0
            c.frozen = False          # a real move means the cell is alive again

        c.best_progress = max(c.best_progress, prog)
        c.best_success = max(c.best_success, success_rate)
        delta = max(-self.max_step, min(self.max_step, delta))
        if delta:
            self.pending[key] = delta

        row = self._row(key, c, succ=success_rate, prog=prog, fail=fail_rate,
                        delta=delta, reason=reason)
        self._reset(c)
        return row, (dict(level=lv, type=ty, delta=delta, reason=reason) if delta else None)

    def _reset(self, c):
        c.episodes = c.successes = c.physical_failures = c.stalls = 0
        c.excluded = 0
        c.excluded_physical_failures = 0
        c.progress = []

    def _row(self, key, c, succ, prog, fail, delta, reason):
        lv, ty = key
        return dict(level=lv, type=ty, window=c.windows, episodes=c.episodes,
                    excluded_low_command=c.excluded, successes=c.successes,
                    excluded_low_command_physical_failures=c.excluded_physical_failures,
                    success_rate=round(succ, 6),
                    progress_median=round(prog, 6),
                    physical_failure_rate=round(fail, 6),
                    stall_rate=round(c.stalls / max(1, c.episodes), 6),
                    best_progress=round(max(c.best_progress, prog), 6),
                    decision=delta, reason=reason,
                    frozen=bool(c.frozen), stagnant_windows=c.stagnant,
                    min_command_distance=self.min_command_distance)

    # ---- application -----------------------------------------------------------
    def take_pending(self, levels, types):
        """up/down masks for the envs currently in a cell that has a pending delta.

        ``levels``/``types`` are per-env integer sequences (terrain_levels / terrain_types).
        The delta is consumed after this call, so one decision moves each env at most once.
        """
        up = [False] * len(levels)
        down = [False] * len(levels)
        for i, (lv, ty) in enumerate(zip(levels, types)):
            key = (int(lv), int(ty))
            delta = self.pending.get(key)
            if delta is None:
                continue
            if delta > 0:
                up[i] = True
            else:
                down[i] = True
        for i, (lv, ty) in enumerate(zip(levels, types)):
            key = (int(lv), int(ty))
            if key in self.pending and (up[i] or down[i]):
                self.pending.pop(key, None)
        return up, down

    def frozen_count(self):
        return sum(1 for c in self.cell.values() if c.frozen)

    def windows_total(self):
        return sum(c.windows for c in self.cell.values())

    @property
    def frozen(self):
        return np.array([[self.cell[(lv,ty)].frozen for ty in range(self.shape[1])] for lv in range(self.shape[0])])

    @property
    def windows(self):
        return np.array([[self.cell[(lv,ty)].windows for ty in range(self.shape[1])] for lv in range(self.shape[0])])

    def state_dict(self):
        return {'version':'window-v2-round4','shape':list(self.shape),
            'parameters':{k:getattr(self,k) for k in ['min_episodes','min_command_distance','promote_gain',
                'promote_success','promote_progress','demote_ratio','demote_fail_rate','guard_fail_rate','freeze_windows','max_step']},
            'cells':[{'level':lv,'type':ty,**asdict(c)} for (lv,ty),c in self.cell.items()],
            'pending':[{'level':lv,'type':ty,'delta':delta} for (lv,ty),delta in self.pending.items()]}

    def load_state_dict(self,state):
        assert state['version']=='window-v2-round4' and tuple(state['shape'])==tuple(self.shape)
        if 'parameters' in state:
            for k,v in state['parameters'].items():
                assert getattr(self,k)==v,(k,'curriculum parameters changed during continuation')
        self.cell={(row['level'],row['type']):CellState(**{k:v for k,v in row.items() if k not in ('level','type')}) for row in state['cells']}
        self.pending={(row['level'],row['type']):row['delta'] for row in state['pending']}
