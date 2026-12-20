"""Serial NDJSON protocol schema for the Bpod hardware test fixture."""

import json
from pathlib import Path
from typing import TypeAlias

import msgspec

from bpod_hardware_testing.constants import (
    BpodDirection,
    DigitalValue,
    Edge,
    ErrorCode,
    HardwareRevision,
    NonNegativeInt,
    PositiveInt,
    PreSyncMode,
    SyncMode,
)

DEFAULT_SCHEMA_PATH: Path = Path("schema") / "protocol.schema.json"

PROTOCOL_VERSION: int = 1

# ---------------------------------------------------------------------------
# Shared data structs
# ---------------------------------------------------------------------------


class ChannelInfo(msgspec.Struct, frozen=True, forbid_unknown_fields=True):
    """Describes a wired Bpod channel exposed by the fixture."""

    name: str
    bpod_direction: BpodDirection


class TimeTrigger(
    msgspec.Struct,
    tag="time",
    tag_field="type",
    frozen=True,
    forbid_unknown_fields=True,
):
    """Open-loop trigger firing at ``at_us`` after ``t = 0`` locks."""

    at_us: NonNegativeInt


class EdgeTrigger(
    msgspec.Struct,
    tag="edge",
    tag_field="type",
    frozen=True,
    forbid_unknown_fields=True,
):
    """Closed-loop trigger that fires on a monitored channel edge."""

    channel: str
    edge: Edge
    delay_us: NonNegativeInt = 0
    max_fires: NonNegativeInt = 1


Trigger: TypeAlias = TimeTrigger | EdgeTrigger
"""Stimulus trigger definition."""


class DriveEvent(msgspec.Struct, frozen=True, forbid_unknown_fields=True):
    """Maps a time or edge trigger to a drive channel action."""

    trigger: Trigger
    channel: str
    value: DigitalValue
    latched: bool = False
    duration_us: PositiveInt | None = None

    def __post_init__(self) -> None:
        """Validate mutual exclusivity of ``latched`` and ``duration_us``.

        Raises
        ------
        ValueError
            If ``latched`` is ``True`` and ``duration_us`` is provided, or if
            ``latched`` is ``False`` and ``duration_us`` is ``None``.
        """
        if self.latched and self.duration_us is not None:
            raise ValueError("duration_us must be None when latched is True")
        if not self.latched and self.duration_us is None:
            raise ValueError("duration_us is required when latched is False")


class ChannelEvent(msgspec.Struct, frozen=True, forbid_unknown_fields=True):
    """Timestamped digital transition on a channel (negative if pre-sync offset)."""

    time_us: int
    value: DigitalValue


class ChannelTrace(msgspec.Struct, frozen=True, forbid_unknown_fields=True):
    """Captured initial value and transition sequence for a single channel."""

    initial_value: DigitalValue
    events: list[ChannelEvent]


# ---------------------------------------------------------------------------
# Host -> Fixture requests (discriminated by "cmd")
# ---------------------------------------------------------------------------


class InfoRequest(
    msgspec.Struct,
    tag="info",
    tag_field="cmd",
    frozen=True,
    forbid_unknown_fields=True,
):
    """Query firmware capabilities and supported hardware revisions."""


class RevisionInfoRequest(
    msgspec.Struct,
    tag="revision_info",
    tag_field="cmd",
    frozen=True,
    forbid_unknown_fields=True,
):
    """Query statically wired channels for a specific Bpod hardware revision."""

    hardware_revision: HardwareRevision


class ResetRequest(
    msgspec.Struct,
    tag="reset",
    tag_field="cmd",
    frozen=True,
    forbid_unknown_fields=True,
):
    """Drive outputs to idle, clear events, and clear non-persistent config."""


class ConfigureRequest(
    msgspec.Struct,
    tag="configure",
    tag_field="cmd",
    frozen=True,
    forbid_unknown_fields=True,
):
    """Select the Bpod hardware revision and active channels under test."""

    hardware_revision: HardwareRevision
    monitor: list[str]
    drive: list[str]
    persistent: bool = False


class SetRequest(
    msgspec.Struct, tag="set", tag_field="cmd", frozen=True, forbid_unknown_fields=True
):
    """Immediately set a configured drive channel while disarmed."""

    channel: str
    value: DigitalValue


class LoadRequest(
    msgspec.Struct, tag="load", tag_field="cmd", frozen=True, forbid_unknown_fields=True
):
    """Replace the active open-loop / closed-loop drive event table."""

    drive_events: list[DriveEvent]


class ArmRequest(
    msgspec.Struct, tag="arm", tag_field="cmd", frozen=True, forbid_unknown_fields=True
):
    """Clear report buffers, snapshot initial values, and start armed run."""

    sync: SyncMode = "immediate"
    sync_channel: str | None = None
    pre_sync: PreSyncMode = "discard"
    timeout_us: PositiveInt | None = None

    def __post_init__(self) -> None:
        """Validate synchronization options for ``ArmRequest``.

        Raises
        ------
        ValueError
            If ``sync_channel`` is provided or ``pre_sync`` is not
            ``"discard"`` when ``sync`` is ``"immediate"``.
        """
        if self.sync == "immediate" and self.sync_channel is not None:
            msg = "sync_channel is only valid when sync is 'first_edge'"
            raise ValueError(msg)
        if self.sync == "immediate" and self.pre_sync != "discard":
            msg = "pre_sync='offset' is only valid when sync is 'first_edge'"
            raise ValueError(msg)


class StopRequest(
    msgspec.Struct, tag="stop", tag_field="cmd", frozen=True, forbid_unknown_fields=True
):
    """Stop execution, return drive channels to idle, and freeze report buffer."""


class ReadRequest(
    msgspec.Struct, tag="read", tag_field="cmd", frozen=True, forbid_unknown_fields=True
):
    """Fetch the captured hardware report from the last run."""


Request: TypeAlias = (
    InfoRequest
    | RevisionInfoRequest
    | ResetRequest
    | ConfigureRequest
    | SetRequest
    | LoadRequest
    | ArmRequest
    | StopRequest
    | ReadRequest
)
"""Union of all valid host-to-fixture request messages."""


# ---------------------------------------------------------------------------
# Fixture -> Host responses (discriminated by "type")
# ---------------------------------------------------------------------------


class InfoResponse(
    msgspec.Struct,
    tag="info",
    tag_field="type",
    frozen=True,
    forbid_unknown_fields=True,
):
    """Firmware capabilities, hardware metadata, and supported revisions."""

    protocol_version: int
    firmware_version: str
    board: str
    max_drive_events: int
    max_report_events: int
    supported_revisions: list[HardwareRevision]
    serial_number: str | None = None


class RevisionInfoResponse(
    msgspec.Struct,
    tag="revision_info",
    tag_field="type",
    frozen=True,
    forbid_unknown_fields=True,
):
    """Wired channel definitions for a specific Bpod hardware revision."""

    hardware_revision: HardwareRevision
    channels: list[ChannelInfo]


class OkResponse(
    msgspec.Struct, tag="ok", tag_field="type", frozen=True, forbid_unknown_fields=True
):
    """Generic acknowledgement for a successfully executed command."""

    cmd: str


class ReportResponse(
    msgspec.Struct,
    tag="report",
    tag_field="type",
    frozen=True,
    forbid_unknown_fields=True,
):
    """Per-channel captured traces for monitored and driven channels."""

    synced: bool
    duration_us: NonNegativeInt
    overflow: bool
    monitored: dict[str, ChannelTrace]
    driven: dict[str, ChannelTrace]


class ErrorResponse(
    msgspec.Struct,
    tag="error",
    tag_field="type",
    frozen=True,
    forbid_unknown_fields=True,
):
    """Error reply returned when a request is rejected or fails."""

    code: ErrorCode
    message: str


Response: TypeAlias = (
    InfoResponse | RevisionInfoResponse | OkResponse | ReportResponse | ErrorResponse
)
"""Union of all valid fixture-to-host response messages."""


# ---------------------------------------------------------------------------
# Serialization helpers
# ---------------------------------------------------------------------------

_encoder = msgspec.json.Encoder()
_request_decoder = msgspec.json.Decoder(Request)
_response_decoder = msgspec.json.Decoder(Response)


def encode_request(req: Request) -> bytes:
    r"""Encode a request message as a single newline-terminated JSON line.

    Parameters
    ----------
    req : Request
        Request struct instance to serialize.

    Returns
    -------
    bytes
        UTF-8 JSON payload terminated with ``b"\n"``.
    """
    return _encoder.encode(req) + b"\n"


def decode_request(data: bytes | str) -> Request:
    """Decode a JSON request line into a typed Request struct.

    Parameters
    ----------
    data : bytes or str
        JSON-encoded request line.

    Returns
    -------
    Request
        Validated request struct instance.
    """
    return _request_decoder.decode(data)


def encode_response(resp: Response) -> bytes:
    r"""Encode a response message as a single newline-terminated JSON line.

    Parameters
    ----------
    resp : Response
        Response struct instance to serialize.

    Returns
    -------
    bytes
        UTF-8 JSON payload terminated with ``b"\n"``.
    """
    return _encoder.encode(resp) + b"\n"


def decode_response(data: bytes | str) -> Response:
    """Decode a JSON response line into a typed Response struct.

    Parameters
    ----------
    data : bytes or str
        JSON-encoded response line.

    Returns
    -------
    Response
        Validated response struct instance.
    """
    return _response_decoder.decode(data)


def build_json_schema() -> dict[str, object]:
    """Build a combined JSON Schema document for Request and Response messages.

    Returns
    -------
    dict[str, object]
        JSON Schema 2020-12 document suitable for exporting to ``schema/``.
    """
    (request_schema, response_schema), defs = msgspec.json.schema_components(
        (Request, Response)
    )
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "Bpod Hardware Testing Serial Protocol",
        "type": "object",
        "protocol_version": PROTOCOL_VERSION,
        "properties": {
            "request": request_schema,
            "response": response_schema,
        },
        "$defs": defs,
    }


def write_json_schema(output_path: Path | str = DEFAULT_SCHEMA_PATH) -> Path:
    """Write the combined protocol JSON Schema document to disk.

    Parameters
    ----------
    output_path : Path or str, optional
        Destination file path. Parent directories are created if missing.
        Defaults to ``schema/protocol.schema.json``.

    Returns
    -------
    Path
        Path to the written JSON Schema file.
    """
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    schema = build_json_schema()
    path.write_text(json.dumps(schema, indent=2) + "\n", encoding="utf-8")
    return path
