"""Expose the vehicle-side timestamp of the latest sample as an attribute.

The car stamps every telemetry payload with ``created_at``. Home Assistant
records state changes at the moment they are written, which is when the
payload *arrived*. After a connectivity drop the car delivers its buffer in
one burst, so every buffered value would otherwise appear to have happened at
the reconnect. The ``vehicle_time`` attribute keeps the car's own time.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from .coordinator import SignalSample

ATTR_VEHICLE_TIME = "vehicle_time"


class VehicleTimeMixin:
    """Mix into a telemetry entity, ahead of the HA entity base class."""

    _vehicle_time: float | None = None

    def _note_sample(self, sample: SignalSample) -> None:
        if sample.payload_created_at is not None:
            self._vehicle_time = sample.payload_created_at

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        base = super().extra_state_attributes  # type: ignore[misc]
        if self._vehicle_time is None:
            return base
        attrs = dict(base or {})
        attrs[ATTR_VEHICLE_TIME] = datetime.fromtimestamp(
            self._vehicle_time, UTC
        ).isoformat()
        return attrs
