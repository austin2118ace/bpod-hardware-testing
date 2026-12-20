"""Constants and shared protocol types for the Bpod hardware test fixture."""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated, Literal, TypeAlias

import msgspec

# ---------------------------------------------------------------------------
# Shared Type Aliases
# ---------------------------------------------------------------------------

NonNegativeInt: TypeAlias = Annotated[int, msgspec.Meta(ge=0)]
"""Integer >= 0."""

PositiveInt: TypeAlias = Annotated[int, msgspec.Meta(gt=0)]
"""Integer > 0."""

DigitalValue: TypeAlias = Literal[0, 1]
"""Digital logic value (0 or 1)."""

Edge: TypeAlias = Literal["rising", "falling", "either"]
"""Digital signal edge transition."""

SyncMode: TypeAlias = Literal["immediate", "first_edge"]
"""Clock t=0 synchronization mode when arming the fixture."""

PreSyncMode: TypeAlias = Literal["discard", "offset"]
"""How events occurring before first_edge sync are handled."""

# ---------------------------------------------------------------------------
# Shared data enums
# ---------------------------------------------------------------------------


class BpodDirection(StrEnum):
    """Channel direction from the Bpod's perspective."""

    INPUT = "input"
    OUTPUT = "output"

    def to_fixture(self) -> FixtureDirection:
        """Return the corresponding direction from the fixture's perspective.

        Returns
        -------
        FixtureDirection
            ``FixtureDirection.DRIVE`` for ``BpodDirection.INPUT``, or
            ``FixtureDirection.MONITOR`` for ``BpodDirection.OUTPUT``.
        """
        return (
            FixtureDirection.DRIVE
            if self is BpodDirection.INPUT
            else FixtureDirection.MONITOR
        )


class FixtureDirection(StrEnum):
    """Channel direction from the fixture's perspective."""

    MONITOR = "monitor"
    DRIVE = "drive"

    def to_bpod(self) -> BpodDirection:
        """Return the corresponding direction from the Bpod's perspective.

        Returns
        -------
        BpodDirection
            ``BpodDirection.OUTPUT`` for ``FixtureDirection.MONITOR``, or
            ``BpodDirection.INPUT`` for ``FixtureDirection.DRIVE``.
        """
        return (
            BpodDirection.OUTPUT
            if self is FixtureDirection.MONITOR
            else BpodDirection.INPUT
        )


class HardwareRevision(StrEnum):
    """Supported Bpod Finite State Machine hardware revisions."""

    BPOD_2_5 = "2.5"
    BPOD_2_PLUS = "2+"


class ErrorCode(StrEnum):
    """Machine-readable error codes returned by the fixture."""

    PARSE_ERROR = "parse_error"
    UNKNOWN_CMD = "unknown_cmd"
    UNSUPPORTED_REVISION = "unsupported_revision"
    INVALID_CHANNEL = "invalid_channel"
    WRONG_DIRECTION = "wrong_direction"
    TOO_MANY_DRIVE_EVENTS = "too_many_drive_events"
    INVALID_STATE = "invalid_state"
    BUSY = "busy"
