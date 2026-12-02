"""Entidad de dominio para el historial de cambios de una etapa."""
from dataclasses import dataclass
from datetime import datetime


@dataclass
class TripStageHistory:
    trip_stage_id: int
    status: str
    changed_by: int
    description: str = ""
    changed_at: datetime | None = None
    id: int | None = None

    def __post_init__(self):
        if self.trip_stage_id <= 0 or self.changed_by <= 0:
            raise ValueError("Etapa y responsable deben tener identificadores válidos.")
        if self.status not in {"pending", "in_progress", "completed"}:
            raise ValueError("Estado histórico de etapa no válido.")
