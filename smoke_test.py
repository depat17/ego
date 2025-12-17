"""Minimal smoke test for the EgoState mechanic.

This is intentionally tiny and dependency-free.
"""

from dramatic_spine import EgoState, Emotion, MemoryScar


def main() -> None:
    ego = EgoState()
    ego.set_emotion_active(Emotion.FEAR, True)
    ego.set_emotion_active(Emotion.GUILT, True)
    ego.add_memory_scar(MemoryScar.NEAR_DEATH_ENCOUNTER)

    snap = ego.snapshot()
    readable = snap.to_readable_dict()

    assert "Fear" in readable["emotions"]
    assert "Guilt" in readable["emotions"]
    assert "Near-death encounter" in readable["memory_scars"]


if __name__ == "__main__":
    main()
