"""

Todo:
    add a BPMCollection class.

    View and controller are much simpler then
"""
import logging
import asyncio
import itertools
import numpy as np
from typing import Sequence

from ophyd_async.core import StandardReadable, Array1D
from ophyd_async.epics.core import epics_signal_r
from ophyd_async.core import SignalR, observe_value, AsyncStatus

from .model import (
    BPMSpectrum as BPMSpectrumModel,
    BPMSpectrumPlane as BPMSpectrumPlaneModel,
    BPMDataPlane as BPMDataPlaneModel,
    BPMData as BPMDataModel,
)

logger = logging.getLogger("bact-vibration")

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


async def aenumerate(aiterable):
    """async version of enumerate

    To be replaced by standard version as soon as available
    """
    cnt = 0
    async for item in aiterable:
        yield cnt, item
        cnt += 1


async def wait_for_new_value(signal: SignalR, timeout=None):
    """ensure that new data arrived

    It is a bit hacky: first value is ignored as this is the one
    to be assumed to be in the cache.

    Need something like SubscriptionStatus(sig, cb, run=False)
    """
    async for cnt, _ in aenumerate(observe_value(signal, timeout=timeout)):
        if cnt >= 1:
            return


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


def unpack_fast(data) -> BPMDataModel:
    """
    Todo:
        make read method already pack the data
        into data model

        caller should provide expected name
    """

    name, *_ = list(data.keys())[0].split("-")

    return BPMDataModel(
        name=name,
        timestamp=int(data[f"{name}-timestamp"]["value"]),
        x=BPMDataPlaneModel(
            values=data[f"{name}-x-tbt_data"]["value"],
        ),
        y=BPMDataPlaneModel(
            values=data[f"{name}-y-tbt_data"]["value"],
        ),
    )



class BPMDataPlane(StandardReadable):
    """

    Todo:
        Read shall wait for new data
    """

    # f"ca://{prefix}:signals:fa.{channel}",

    def __init__(self, prefix: str, *, name: str, channel: str):
        with self.add_children_as_readables():
            self.tbt_data = epics_signal_r(
                Array1D[np.int32],
                f"ca://{prefix}:signals:tdp_synth.{channel}",
                name="spec",
            )
        super().__init__(name=name)

    @AsyncStatus.wrap
    async def read(self):
        await wait_for_new_value(self.tbt_data, timeout=20)
        return await super().read()


class BPMData(StandardReadable):
    def __init__(self, prefix: str, *, name: str):
        with self.add_children_as_readables():
            self.x = BPMDataPlane(prefix=prefix, name="x", channel="X")
            self.y = BPMDataPlane(prefix=prefix, name="y", channel="Y")
            self.timestamp = epics_signal_r(
                str,
                f"ca://{prefix}:signals:tdp_synth.MT",
                name="spec",
            )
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


def bessyii_bpms():
    """
    Todo: should get bpm names from configuration
    """
    bpm_names_fmt = [
        "bpmz{:d}d{:d}r",
        "bpmz{:d}t{:d}r",
    ]
    tmp = itertools.chain(
        *[
            [
                [fmt.format(cnt, sector) for cnt in range(1, 8)]
                for fmt in bpm_names_fmt
            ]
            for sector in range(1, 8)
        ]
    )
    bpm_names = list(itertools.chain(*tmp))

    bpm_names = bpm_names[4:] + bpm_names[:4]
    bpm_names.remove("bpmz5d6r")
    # bpm_names = bpm_names[:5]
    bpms = [BPMData(prefix=name.upper(), name=name) for name in bpm_names]
    return bpms


def concatenate(data: Sequence[BPMDataModel]) -> BPMDataModel:
    names = [d.name for d in data]
    assert len( list(set(names)) ) == 1
    return BPMDataModel(
        x=concatenate_one([d.x for d in data]),
        y=concatenate_one([d.y for d in data]),
        name=data[0].name,
        timestamp=[d.timestamp for d in data]
    )


def concatenate_one(data: Sequence[BPMDataPlaneModel]) -> BPMDataPlaneModel:
    return BPMDataPlaneModel(values=np.concatenate([d.values for d in data]))


async def connect_to_one(t_bpm, timeout=3):
    logger.debug(f"Connecting to {t_bpm.name} with {timeout=}")
    try:
        r = await asyncio.wait_for(t_bpm.connect(), timeout=timeout)
    except Exception as e:
        logger.error(f"Failed to conenect to bpm {t_bpm.name}")
        raise e
    return r


async def connect(t_bpms, timeout=3):
    """

    Todo: make method of BPM collection
    """
    await asyncio.wait_for(
        asyncio.gather(*[connect_to_one(t_bpm, timeout=timeout) for t_bpm in t_bpms]), timeout=timeout+5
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
    name = t_bpm.name
    try:
        logger.debug(f"reading bpm {name}")
        d = await t_bpm.read()
    except Exception:
        logger.error(f"Failed reading bpm {name}")
    return unpack_fast(d)
