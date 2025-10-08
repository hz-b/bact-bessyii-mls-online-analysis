from dataclasses import dataclass
from typing import Sequence


@dataclass
class BPMDataPlane:
    values: Sequence[float]

@dataclass
class BPMData:
    x: BPMDataPlane
    y: BPMDataPlane
    name: str


@dataclass
class BPMSpectrumPlane:
    values: Sequence[float]
    valid: bool


@dataclass
class BPMSpectrum:
    x: BPMSpectrumPlane
    y: BPMSpectrumPlane
    name: str
