import numpy as np
from ophyd_async.core import StandardReadable, Array1D
from ophyd_async.epics.core import epics_signal_r


class BPMSpectrumPlane(StandardReadable):
    def __init__(self, prefix: str, *, name: str, channel: str):
        with self.add_children_as_readables():
            self.spectrum = epics_signal_r(
                Array1D[np.float64], f"ca://{prefix}:wf:{channel}:data:out", name="spec"
            )
            self.frok = epics_signal_r(
                float, f"ca://{prefix}:wf:{channel}.spec.FROK", name="frok"
            )
        super().__init__(name=name)


class BPMSpectrum(StandardReadable):
    def __init__(self, prefix: str, *, name: str):
        with self.add_children_as_readables():
            self.x = BPMSpectrumPlane(prefix=prefix, name="x", channel="X")
            self.y = BPMSpectrumPlane(prefix=prefix, name="y", channel="Y")
        super().__init__(name=name)
