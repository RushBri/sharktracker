from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class PingData:
    """One shark position reported by a data source."""

    shark_name: str
    species: str
    latitude: float
    longitude: float
    timestamp: datetime
    is_simulated: bool
    length_m: float | None = None
    weight_kg: float | None = None


class DataSource(ABC):
    """Contract that every data source (simulator, OBIS, OCEARCH) must follow."""

    @abstractmethod
    def fetch_new_pings(self) -> list[PingData]:
        """Return a list of pings. Must not write to the database."""