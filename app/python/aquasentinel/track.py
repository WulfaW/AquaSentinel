"""Link detections across frames into tracks.

Greedy nearest-neighbour matching. Identities may swap when two animals cross;
that's acceptable because every downstream metric is a population average.
"""

from dataclasses import dataclass, field

import numpy as np

from .detect import Detection


@dataclass(eq=False)
class Track:
    id: int
    points: list[tuple[int, float, float]] = field(default_factory=list)  # (frame, x, y)
    missed: int = 0

    @property
    def last_frame(self) -> int:
        return self.points[-1][0]

    @property
    def last_xy(self) -> tuple[float, float]:
        return self.points[-1][1], self.points[-1][2]


class Tracker:
    def __init__(self, max_jump_px: float, max_missed: int = 5, max_points: int = 300):
        self.max_jump_px = max_jump_px  # largest plausible move in one frame
        self.max_missed = max_missed  # frames a track may go undetected before it's dropped
        self.max_points = max_points  # history kept per track (for drawing trails)
        self.tracks: list[Track] = []
        self._next_id = 1

    def update(self, frame_idx: int, detections: list[Detection]) -> list[tuple[Track, float]]:
        """Match detections to tracks. Returns (track, step) for every track that
        continued this frame, where step is its movement in px per frame."""
        pairs = []
        if self.tracks and detections:
            last = np.array([t.last_xy for t in self.tracks])
            det = np.array([(d.x, d.y) for d in detections])
            dist = np.linalg.norm(last[:, None, :] - det[None, :, :], axis=2)
            gaps = np.array([frame_idx - t.last_frame for t in self.tracks])
            gate = self.max_jump_px * gaps  # a track unseen for k frames may have moved k steps
            for ti, di in zip(*np.unravel_index(np.argsort(dist, axis=None), dist.shape)):
                if dist[ti, di] <= gate[ti]:
                    pairs.append((ti, di))

        used_tracks, used_dets, steps = set(), set(), []
        for ti, di in pairs:
            if ti in used_tracks or di in used_dets:
                continue
            used_tracks.add(ti)
            used_dets.add(di)
            track, d = self.tracks[ti], detections[di]
            px, py = track.last_xy
            step = float(np.hypot(d.x - px, d.y - py)) / (frame_idx - track.last_frame)
            track.points.append((frame_idx, d.x, d.y))
            del track.points[: -self.max_points]
            track.missed = 0
            steps.append((track, step))

        survivors = []
        for ti, track in enumerate(self.tracks):
            if ti not in used_tracks:
                track.missed += 1
            if track.missed <= self.max_missed:
                survivors.append(track)
        for di, d in enumerate(detections):
            if di not in used_dets:
                survivors.append(Track(self._next_id, [(frame_idx, d.x, d.y)]))
                self._next_id += 1
        self.tracks = survivors
        return steps
