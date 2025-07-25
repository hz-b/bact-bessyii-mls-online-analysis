"""
Todo:
    rework loops
    I guess one loop should be enough

    Make controller a class
"""
import asyncio
import sys

import numpy as np

from .bpms import mls_bpms, connect, read
from .view import Plotter

# Todo: move to startup
# Create grid ... bpm's times frequency
# here up to frequency 60 Hz
# need to make it automatic that it uses
# waveform record parameters
# todo:
s = np.linspace(0, 28, 28)
f = np.linspace(0, 60, 60 * 4 + 1)
S, F = np.meshgrid(s, f)
Z = np.zeros(S.shape, dtype=float)


plotter = Plotter(X=S, Y=F, Z=Z)
t_bpms = mls_bpms()


# Async update loop
async def update_surface():
    while True:
        # assuming that data it awaits returned in the same shape
        data = await read(t_bpms)
        tmp = [d.s.values for d in data]
        # preprocess data
        plotter.update_coordinates(np.ravel(tmp) / 1e3)
        await asyncio.sleep(1.0)
        sys.stderr.write(".")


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
