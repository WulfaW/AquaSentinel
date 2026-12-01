"""Link detections across frames into tracks.

Greedy nearest-neighbour matching. Identities may swap when two animals cross;
that's acceptable because every downstream metric is a population average.

Works on timestamps rather than frame numbers, so speeds stay correct when the
live frame rate varies.
"""

from dataclasses import dataclass, field

import numpy as np

from .detect import Detection


@dataclass(eq=False)
class Track:
    id: int
    points: list[tuple[float, float, float]] = field(default_factory=list)  # (t_s, x, y)
    missed: int = 0

    @property
    def last_t(self) -> float:
        return self.points[-1][0]

    @property
    def last_xy(self) -> tuple[float, float]:
        return self.points[-1][1], self.points[-1][2]


class Tracker:
    def __init__(self, max_speed_px_s: float, max_missed: int = 5, max_points: int = 300,
                 speed_interval_s: float = 0.0):
        self.max_speed_px_s = max_speed_px_s  # fastest plausible swimming, links beyond this are rejected
        # 0: speed from one frame to the next (the original method). > 0: speed over a chord of at
        # least this many seconds of the track, which makes centroid jitter count far less and the
        # result depend less on the frame rate, at the cost of cutting corners on curved paths.
        # Off until it has been compared on real recordings (docs/bilim/algoritma-denetimi.md).
        if not 0 <= speed_interval_s <= 5:
            raise ValueError(f"speed_interval_s must be between 0 and 5 s, got {speed_interval_s}")
        self.speed_interval_s = speed_interval_s
        self.max_missed = max_missed  # frames a track may go undetected before it's dropped
        self.max_points = max_points  # history kept per track (for drawing trails)
        self.tracks: list[Track] = []
        self._next_id = 1

    def update(self, t_s: float, detections: list[Detection]) -> list[tuple[Track, float]]:
        """Match detections to tracks. Returns (track, speed in px/s) for every
        track that continued this frame."""
        pairs = []
        if self.tracks and detections:
            last = np.array([t.last_xy for t in self.tracks])
            det = np.array([(d.x, d.y) for d in detections])
            dist = np.linalg.norm(last[:, None, :] - det[None, :, :], axis=2)
            dt = np.array([max(t_s - t.last_t, 1e-6) for t in self.tracks])
            gate = self.max_speed_px_s * dt  # a track unseen for longer may have moved further
            for ti, di in zip(*np.unravel_index(np.argsort(dist, axis=None), dist.shape)):
                if dist[ti, di] <= gate[ti]:
                    pairs.append((ti, di))

        used_tracks, used_dets, speeds = set(), set(), []
        for ti, di in pairs:
            if ti in used_tracks or di in used_dets:
                continue
            used_tracks.add(ti)
            used_dets.add(di)
            track, d = self.tracks[ti], detections[di]
            px, py = track.last_xy
            speed = float(np.hypot(d.x - px, d.y - py)) / max(t_s - track.last_t, 1e-6)
            track.points.append((t_s, d.x, d.y))
            del track.points[: -self.max_points]
            track.missed = 0
            if self.speed_interval_s > 0:
                speed = self._chord_speed(track)
                if speed is None:  # track still shorter than the interval
                    continue
            speeds.append((track, speed))

        survivors = []
        for ti, track in enumerate(self.tracks):
            if ti not in used_tracks:
                track.missed += 1
            if track.missed <= self.max_missed:
                survivors.append(track)
        for di, d in enumerate(detections):
            if di not in used_dets:
                survivors.append(Track(self._next_id, [(t_s, d.x, d.y)]))
                self._next_id += 1
        self.tracks = survivors
        return speeds

    def _chord_speed(self, track: Track) -> float | None:
        """Straight-line speed from the latest point at least speed_interval_s old to the newest."""
        t, x, y = track.points[-1]
        for t0, x0, y0 in reversed(track.points[:-1]):
            if t - t0 >= self.speed_interval_s:
                return float(np.hypot(x - x0, y - y0)) / (t - t0)
        return None

    def clear(self) -> None:
        """Forget every track (after a gap in the frames, old positions can't be linked safely)."""
        self.tracks = []
