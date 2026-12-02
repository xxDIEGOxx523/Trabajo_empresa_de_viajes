"""Entidad de dominio TripStage."""
from dataclasses import dataclass
from datetime import datetime


@dataclass
class TripStage:
    departure_id: int
    stage_name: str
    status: str = "pending"
    description: str = ""
    updated_by: int = 0
    updated_at: datetime | None = None
    id: int | None = None

    def __post_init__(self):
        self.stage_name = self.stage_name.strip()
        if self.departure_id <= 0 or len(self.stage_name) < 3:
            raise ValueError("La salida y el nombre de etapa deben ser válidos.")
        if self.status not in {"pending", "in_progress", "completed"}:
            raise ValueError("Estado de etapa no válido.")
