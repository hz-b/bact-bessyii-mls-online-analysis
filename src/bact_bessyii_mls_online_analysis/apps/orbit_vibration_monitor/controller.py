# Run asyncio loop alongside the VTK render loop
import asyncio
import itertools

import numpy as np

from .bpms import BPMSpectrum
from .view import Plotter

# Create grid
x = np.linspace(0, 28, 28)
y = np.linspace(0, 50, 51 * 4)
X, Y = np.meshgrid(x, y)
Z = np.zeros(X.shape, dtype=float)

plotter = Plotter(X=X, Y=Y, Z=Z)

# Todo: should get bpm names from configuration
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


# Async update loop
async def update_surface():
    t = 0.0
    while True:
        data = await asyncio.wait_for(
            asyncio.gather([bpm.read() for bpm in bpms]), timeout=3
        )
        # preprocess data
        plotter.update_coordinates(Z_new)
        t += 0.2


async def main():
    # Run asyncio loop
    asyncio.create_task(update_surface())
    plotter.show()
    while plotter:
        flag = await plotter.update()
        if not flag:
            break
        await asyncio.sleep(0.01)  # allow the GUI to refresh
