from dataclasses import dataclass
@dataclass
class Magazzino:
    id: int
    nome: str
    citta: str
    superficie: float
    capienza: int
    attivo: str