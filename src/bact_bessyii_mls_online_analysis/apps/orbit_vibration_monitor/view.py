import asyncio

import pyvista as pv


class Plotter:
    def __init__(self, X, Y, Z):
        grid = pv.StructuredGrid(X, Y, Z)
        plotter = pv.Plotter()
        plotter.add_mesh(grid, cmap="viridis", name="surface", show_edges=False)
        self.grid = grid
        self.plotter = plotter

    def update_coordinates(self, Z):
        self.grid.points[:, 2] = Z.ravel()
        self.plotter.update_coordinates(self.grid.points, render=True)

    async def update(self):
        if self.plotter.iren.initialized:
            self.plotter.update()
            await asyncio.sleep(0.01)
            return True
        return False

    def show(self):
        self.plotter.show(auto_close=False, interactive_update=True)
