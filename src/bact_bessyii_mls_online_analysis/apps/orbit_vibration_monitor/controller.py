"""
Todo:
    rework loops
    I guess one loop should be enough

    Make controller a class
"""
import asyncio
import sys

import numpy as np

from .bpms import mls_bpms, bessyii_bpms, connect, concatenate, read
from .view import Plotter
from .calc import bpm_data_to_spectrum

stream = sys.stderr

# Todo: move to startup
# Create grid ... bpm's times frequency
# here up to frequency 60 Hz
# need to make it automatic that it uses
# waveform record parameters
# todo:
s = np.linspace(0, 97, 97)
f = np.linspace(1, 300, 300*10-1)
f = np.linspace(1, 15, 15*10-1)
S, F = np.meshgrid(s, f)
Z = np.zeros(S.shape, dtype=float)


plotter = Plotter(X=S, Y=F, Z=Z)
t_bpms = bessyii_bpms()


# Async update loop
async def update_surface():
    while True:
        # assuming that data it awaits returned in the same shape
        async def _read(t):
            r = await read(t_bpms)
            stream.write(".")
            stream.flush()
            return r
        collection = [await _read(t_bpms) for i in range(10)]
        transposed = map(list, zip(*collection))
        data = [concatenate(t) for t in transposed]
        spec = [bpm_data_to_spectrum(d) for d in data]
        tmp = [(d.x.values[1:len(f)+1]).real for d in spec]
        # print(f"Processing {len(spec)} bpm spectra, each spectrum of length {len(spec[0].x.values)}")
        # preprocess data
        plotter.update_coordinates(np.ravel(np.array(tmp)) / 1e3 / 1e4)
        await asyncio.sleep(1.0)
        stream.write(":")
        stream.flush()


async def main():
    # Run asyncio loop
    await connect(t_bpms)

    asyncio.create_task(update_surface())
    plotter.show()
    while plotter:
        flag = await plotter.update()
        if not flag:
            break
        await asyncio.sleep(0.1)  # allow the GUI to refresh
