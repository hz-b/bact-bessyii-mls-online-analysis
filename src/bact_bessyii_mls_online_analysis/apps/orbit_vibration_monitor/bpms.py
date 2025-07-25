"""

Todo:
    add a BPMCollection class.

    View and controller are much simpler then
"""
import asyncio
import itertools
import numpy as np

from ophyd_async.core import StandardReadable, Array1D
from ophyd_async.epics.core import epics_signal_r

from .model import (
    BPMSpectrum as BPMSpectrumModel,
    BPMSpectrumPlane as BPMSpectrumPlaneModel,
)


def unpack(data) -> BPMSpectrumModel:
    """
    Todo:
        make read method already pack the data
        into data model

        caller should provide expected name
    """

    name, *_ = list(data.keys())[0].split("-")

    return BPMSpectrumModel(
        name=name,
        x=BPMSpectrumPlaneModel(
            values=data[f"{name}-x-spectrum"]["value"],
            valid=data[f"{name}-x-frok"]["value"],
        ),
        y=BPMSpectrumPlaneModel(
            values=data[f"{name}-x-spectrum"]["value"],
            valid=data[f"{name}-x-frok"]["value"],
        ),
    )


class BPMSpectrumPlane(StandardReadable):
    """

    Todo:
        Read shall wait for new data
    """

    def __init__(self, prefix: str, *, name: str, channel: str):
        with self.add_children_as_readables():
            self.spectrum = epics_signal_r(
                Array1D[np.float64],
                f"ca://{prefix}:wf:{channel}:out:data:sel",
                name="spec",
            )
            self.frok = epics_signal_r(
                int, f"ca://{prefix}:wf:{channel}:process.FROK", name="frok"
            )
        super().__init__(name=name)


class BPMSpectrum(StandardReadable):
    def __init__(self, prefix: str, *, name: str):
        with self.add_children_as_readables():
            self.x = BPMSpectrumPlane(prefix=prefix, name="x", channel="X")
            self.y = BPMSpectrumPlane(prefix=prefix, name="y", channel="Y")
        super().__init__(name=name)


def mls_bpms():
    """
    Todo: should get bpm names from configuration
    """
    bpm_names_fmt = [
        "bpmz{:d}k1rp",
        "bpmz{:d}l2rp",
        "bpmz{:d}k3rp",
        "bpmz{:d}l4rp",
    ]
    bpm_names = list(
        itertools.chain(
            *[[fmt.format(cnt) for cnt in range(1, 8)] for fmt in bpm_names_fmt]
        )
    )

    bpm_names = bpm_names[2:] + bpm_names[:2]

    bpms = [BPMSpectrum(prefix=name.upper(), name=name) for name in bpm_names]
    return bpms


async def connect(t_bpms, timeout=3):
    """

    Todo: make method of BPM collection
    """
    await asyncio.wait_for(
        asyncio.gather(*[t_bpm.connect() for t_bpm in t_bpms]), timeout=timeout
    )


async def read(t_bpms, timeout=3):
    """

    Todo: make method of BPM collection
    """
    return await asyncio.wait_for(
        asyncio.gather(*[unpack_read(t_bpm) for t_bpm in t_bpms]), timeout=timeout
    )


async def unpack_read(t_bpm):
    """

    Todo:
        properly not needed any more when the items above
        are part of the package
    """
    return unpack(await t_bpm.read())
