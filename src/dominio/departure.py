"""Entidad de dominio Departure (salida programada)."""
from dataclasses import dataclass
from datetime import date


@dataclass
class Departure:
    package_id: int
    departure_date: date
    return_date: date
    capacity: int
    reserved_count: int = 0
    status: str = "available"
    id: int | None = None

    def __post_init__(self):
        if self.package_id <= 0:
            raise ValueError("El paquete debe tener un identificador válido.")
        if self.return_date < self.departure_date:
            raise ValueError("El regreso no puede ser anterior a la salida.")
        if self.capacity <= 0 or self.reserved_count < 0:
            raise ValueError("La capacidad y los cupos reservados no son válidos.")
        if self.reserved_count > self.capacity:
            raise ValueError("Los cupos reservados no pueden superar la capacidad.")
        if self.status not in {"available", "closed", "cancelled"}:
            raise ValueError("Estado de salida no válido.")

    @property
    def available_seats(self):
        return self.capacity - self.reserved_count
