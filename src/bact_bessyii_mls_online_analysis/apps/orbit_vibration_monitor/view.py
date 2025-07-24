import asyncio

import pyvista as pv
from matplotlib import colormaps


class Plotter:
    def __init__(self, X, Y, Z):
        grid = pv.StructuredGrid(X, Y, Z)
        grid["mag"] = Z.ravel()
        
        plotter = pv.Plotter()
        plotter.add_mesh(grid, cmap="viridis", name="surface", show_edges=False)
        plotter.show_bounds(
            xtitle="bpms",
            ytitle="frequency",
            ztitle="mag",
            show_zlabels=True,
            font_size=26,
            color="k"
        )
        plotter.add_mesh(grid, cmap=colormaps["viridis"], show_scalar_bar=True)
        self.grid = grid
        self.plotter = plotter

    def update_coordinates(self, Z):
        self.grid.points[:, 2] = Z.ravel()
        self.grid["mag"] = Z.ravel()
        self.plotter.update_coordinates(self.grid.points, render=True)

    async def update(self):
        if self.plotter.iren.initialized:
            self.plotter.update()
            await asyncio.sleep(0.01)
            return True
        return False

    def show(self):
        self.plotter.show(auto_close=False, interactive_update=True)
