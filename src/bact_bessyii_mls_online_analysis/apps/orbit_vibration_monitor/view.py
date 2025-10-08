import asyncio
import sys

import pyvista as pv
from matplotlib import colormaps


stream = sys.stderr

class Plotter:
    """

    Todo:
        Make plotter ready to extend data on both sides
        Indicate the extension area: e.g. by reducing alpha value
        Reason: make it easy to see what happens around
                injection area

        Plotter should scale Z values for 3D
        Then colouring can be according to real values

        Colourbar shall be properly made
    """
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
            color="k",
        )
        plotter.add_mesh(grid, cmap=colormaps["viridis"], show_scalar_bar=True)
        self.grid = grid
        self.plotter = plotter

    def update_coordinates(self, Z):
        """
        Todo:
            rename to: update_data ?
        """
        self.grid.points[:, 2] = Z.ravel()
        self.grid["mag"] = Z.ravel()
        # self.grid.modified(
        # stream.write("rendering")
        # stream.flush()
        self.plotter.render()
        # self.plotter.update_coordinates(self.grid.points, render=True)

    async def update(self):
        """
        Todo:
            asyncio sleep should be removed from here

            find out how to react to a window close
        """
        if self.plotter.iren.initialized:
            self.plotter.update()
            await asyncio.sleep(0.01)
            return True
        return False

    def show(self):
        self.plotter.show(auto_close=False, interactive_update=True)
