"""Entidad de dominio ReservationPassenger."""
from dataclasses import dataclass


@dataclass
class ReservationPassenger:
    reservation_id: int
    full_name: str
    age: int | None = None
    id: int | None = None

    def __post_init__(self):
        self.full_name = self.full_name.strip()
        if self.reservation_id <= 0 or len(self.full_name) < 3:
            raise ValueError("La reserva y el nombre del pasajero deben ser válidos.")
        if self.age is not None and not 0 <= self.age <= 120:
            raise ValueError("La edad del pasajero debe estar entre 0 y 120.")
