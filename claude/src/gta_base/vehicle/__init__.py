"""Veículo: modelo de condução, rodas e âncoras — tudo puro."""

from gta_base.vehicle.model import (
    INITIAL_VEHICLE_STATE,
    VehicleState,
    max_steer_for_speed,
    update_vehicle,
)

__all__ = [
    "INITIAL_VEHICLE_STATE",
    "VehicleState",
    "max_steer_for_speed",
    "update_vehicle",
]
