from dataclasses import dataclass
from typing import Sequence


@dataclass
class BPMSpectrumPlane:
    values: Sequence[float]
    valid: bool

    
@dataclass
class BPMSpectrum:
    x: BPMSpectrumPlane
    y: BPMSpectrumPlane
    name: str
