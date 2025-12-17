"""EgoState mechanic (DRAMATIC SPINE v1).

This module is intentionally limited to what is explicitly defined in
`DRAMATIC_SPINE.md`.

Implements:
- The five defined emotions
- Memory scars (persistent emotional events)
- A readable emotional snapshot for NPC behavior selection

Does NOT implement:
- Combat
- AI Author logic
- Gameplay rules
- Alliance & betrayal logic
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, FrozenSet, Iterable, List, Mapping, Sequence, Tuple


class Emotion(str, Enum):
    """The only emotions that exist (DRAMATIC_SPINE.md §1)."""

    FEAR = "Fear"
    PRIDE = "Pride"
    HATRED = "Hatred"
    GUILT = "Guilt"
    LOYALTY = "Loyalty"


class MemoryScar(str, Enum):
    """The only memory scars that can be stored (DRAMATIC_SPINE.md §3)."""

    PUBLIC_HUMILIATION = "Public humiliation"
    NEAR_DEATH_ENCOUNTER = "Near-death encounter"
    BETRAYAL_BY_ALLY = "Betrayal by ally"
    FAILURE_TO_PROTECT_SOMEONE = "Failure to protect someone"
    WITNESSING_EXTREME_VIOLENCE = "Witnessing extreme violence"
    BEING_SPARED_BY_AN_ENEMY = "Being spared by an enemy"


# Behavior-driving descriptors explicitly attached to each emotion in §1.
# These are *not* gameplay rules; they are the document's plain-language
# behavior drivers exposed for NPC behavior selection.
_EMOTION_BEHAVIOR_DRIVERS: Mapping[Emotion, FrozenSet[str]] = {
    Emotion.FEAR: frozenset({"hesitation", "avoidance", "flight"}),
    Emotion.PRIDE: frozenset({"taunting", "dominance", "humiliation"}),
    Emotion.HATRED: frozenset({"obsession", "cruelty", "revenge"}),
    Emotion.GUILT: frozenset({"protection", "hesitation", "self-sacrifice"}),
    Emotion.LOYALTY: frozenset({"alliance", "defense", "betrayal pain"}),
}


# Player-readable visible behaviors (§2). The document does not define a
# complete mapping from emotions/scars to these behaviors, so EgoState
# only exposes this list verbatim.
VISIBLE_BEHAVIORS: Tuple[str, ...] = (
    "Hesitates before acting",
    "Taunts or humiliates opponents",
    "Flees or repositions defensively",
    "Protects another NPC",
    "Obsessively targets the same enemy",
    "Freezes or panics under pressure",
    "Fights recklessly",
    "Begs or retreats",
)


@dataclass(slots=True)
class EgoSnapshot:
    """A readable snapshot for downstream NPC behavior selection."""

    emotions_active: Tuple[Emotion, ...]
    emotion_behavior_drivers: Mapping[Emotion, FrozenSet[str]]
    memory_scars: Tuple[MemoryScar, ...]

    def to_readable_dict(self) -> Dict[str, object]:
        """Return a JSON-serializable representation."""

        return {
            "emotions": {
                e.value: {
                    "active": True,
                    "behavior_drivers": sorted(self.emotion_behavior_drivers[e]),
                }
                for e in self.emotions_active
            },
            "memory_scars": [s.value for s in self.memory_scars],
        }


@dataclass(slots=True)
class EgoState:
    """Stores the emotional state and memory scars.

    This class is a storage + inspection surface only. It intentionally does not
    encode rules about how emotions change over time, how conflicts resolve, or
    how alliances/betrayals work.
    """

    _active: Dict[Emotion, bool] = field(
        default_factory=lambda: {e: False for e in Emotion}
    )
    _memory_scars: List[MemoryScar] = field(default_factory=list)

    # ---- Emotions ----

    def set_emotion_active(self, emotion: Emotion, active: bool) -> None:
        """Mark an emotion as active/inactive."""

        self._active[emotion] = bool(active)

    def is_emotion_active(self, emotion: Emotion) -> bool:
        """Return whether the emotion is currently active."""

        return bool(self._active.get(emotion, False))

    def active_emotions(self) -> Tuple[Emotion, ...]:
        """Return all active emotions (order: Emotion enum order)."""

        return tuple(e for e in Emotion if self.is_emotion_active(e))

    def emotion_behavior_drivers(self, emotion: Emotion) -> FrozenSet[str]:
        """Return the document-defined behavior-driving descriptors for an emotion."""

        return _EMOTION_BEHAVIOR_DRIVERS[emotion]

    def active_behavior_drivers(self) -> FrozenSet[str]:
        """Union of behavior-driving descriptors for all active emotions."""

        drivers = set()
        for e in self.active_emotions():
            drivers.update(_EMOTION_BEHAVIOR_DRIVERS[e])
        return frozenset(drivers)

    # ---- Memory scars ----

    def add_memory_scar(self, scar: MemoryScar) -> None:
        """Permanently store a meaningful event (§3).

        The document does not define deduplication, expiration, or weighting.
        This method preserves insertion order.
        """

        self._memory_scars.append(scar)

    def memory_scars(self) -> Tuple[MemoryScar, ...]:
        """Return all stored scars in insertion order."""

        return tuple(self._memory_scars)

    def has_memory_scar(self, scar: MemoryScar) -> bool:
        """Return True if the given scar has been stored."""

        return scar in self._memory_scars

    # ---- Readable surface for NPC behavior selection ----

    def snapshot(self) -> EgoSnapshot:
        """Return a stable, readable snapshot of the current EgoState."""

        active = self.active_emotions()
        # Only include drivers for emotions that are active.
        drivers = {e: _EMOTION_BEHAVIOR_DRIVERS[e] for e in active}
        return EgoSnapshot(
            emotions_active=active,
            emotion_behavior_drivers=drivers,
            memory_scars=self.memory_scars(),
        )
