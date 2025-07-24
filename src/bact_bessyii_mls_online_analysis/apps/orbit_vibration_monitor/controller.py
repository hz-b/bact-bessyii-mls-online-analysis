# Run asyncio loop alongside the VTK render loop
import asyncio
import itertools
import sys

import numpy as np

from .bpms import mls_bpms, connect, read
from .view import Plotter

# Create grid
x = np.linspace(0, 28, 28)
y = np.linspace(0, 60, 60 * 4 +1)
X, Y = np.meshgrid(x, y)
Z = np.zeros(X.shape, dtype=float)



plotter = Plotter(X=X, Y=Y, Z=Z)
t_bpms = mls_bpms()

# Async update loop
async def update_surface():
    while True:
        # assuming that data is alwats returned in the same shape
        data = await read(t_bpms)
        tmp = [d.x.values for d in data]
        # preprocess data
        plotter.update_coordinates(np.ravel(tmp)/1e3)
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
