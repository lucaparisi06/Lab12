from dataclasses import dataclass
@dataclass
class Rotta:
    id_magazzino1: int
    id_magazzino2: int
    distanza: float
    tipo_strada: str