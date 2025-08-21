from ursina import Entity, PointLight, color
from typing import List


class Lighting:
    """
    Class responsible for placing light sources and ceiling lamps in the maze.

    Iterates through the maze grid and adds decorative emissive cubes and point
    lights at regular intervals to simulate ceiling lighting.
    """

    def __init__(self, maze: List[List[int]], cell_size: float, ceiling_y: float = 1.8) -> None:
        """
        Initialize lighting objects in the maze.

        :param maze: 2D grid representation of the maze, where 1 means floor/walkable cell.
        :type maze: List[List[int]]
        :param cell_size: Size of a single maze cell in world units.
        :type cell_size: float
        :param ceiling_y: Height of the ceiling where lights are placed. Defaults to 1.8.
        :type ceiling_y: float, optional
        :return: None
        :rtype: None
        """
        for y in range(1, len(maze), 4):
            for x in range(1, len(maze[0]), 4):
                if maze[y][x] == 1:
                    wx = (x - len(maze[0]) // 2) * cell_size
                    wz = (y - len(maze) // 2) * cell_size
                    Entity(
                        model='cube',
                        scale=(1.5, 0.1, 1.5),
                        position=(wx, ceiling_y - 0.05, wz),
                        color=color.rgb(255, 255, 230),
                        emissive_color=color.rgb(255, 255, 200)
                    )
                    PointLight(
                        position=(wx, ceiling_y - 0.2, wz),
                        color=color.rgb(255, 255, 220)
                    )
