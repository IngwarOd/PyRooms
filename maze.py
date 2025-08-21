import random
from random import shuffle
from typing import List, Tuple, Optional
from ursina import Entity, load_texture, color


class MazeGenerator:
    """
    Generates a random maze using depth-first search (DFS) with backtracking.
    """

    def __init__(self, width: int, height: int) -> None:
        """
        Initialize the maze generator.

        :param width: Desired width of the maze (will be made odd if even).
        :type width: int
        :param height: Desired height of the maze (will be made odd if even).
        :type height: int
        """
        self.width: int = width if width % 2 == 1 else width + 1
        self.height: int = height if height % 2 == 1 else height + 1
        self.maze: List[List[int]] = [[0 for _ in range(self.width)] for _ in range(self.height)]
        self.visited: List[List[bool]] = [[False for _ in range(self.width)] for _ in range(self.height)]
        self.start: Tuple[int, int] = (1, self.height // 2)
        self.exit: Optional[Tuple[int, int]] = None

    def generate(self) -> None:
        """
        Generate the maze layout using DFS and determine the farthest exit point.

        :return: None
        :rtype: None
        """
        self._dfs(self.start[0], self.start[1])
        self.exit = self.find_farthest_open_cell(self.start)
        self._carve_exit()

    def _dfs(self, x: int, y: int) -> None:
        """
        Perform depth-first search to carve maze paths.

        :param x: Current x position in the maze.
        :type x: int
        :param y: Current y position in the maze.
        :type y: int
        :return: None
        :rtype: None
        """
        self.visited[y][x] = True
        self.maze[y][x] = 1
        dirs = [(2, 0), (-2, 0), (0, 2), (0, -2)]
        shuffle(dirs)
        for dx, dy in dirs:
            nx, ny = x + dx, y + dy
            if 0 < nx < self.width and 0 < ny < self.height and not self.visited[ny][nx]:
                self.maze[y + dy // 2][x + dx // 2] = 1
                self._dfs(nx, ny)

    def _carve_exit(self) -> None:
        """
        Carve an exit cell in the maze at the determined exit point.

        :return: None
        :rtype: None
        """
        if self.exit:
            x, y = self.exit
            self.maze[y][x] = 1

    def add_dead_ends(self) -> None:
        """
        Randomly adds dead ends to the maze by removing some passages.

        :return: None
        :rtype: None
        """
        for y in range(1, self.height - 1):
            for x in range(1, self.width - 1):
                if self.maze[y][x] == 1:
                    neighbors = 0
                    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                        if self.maze[y + dy][x + dx] == 1:
                            neighbors += 1
                    if neighbors == 2 and random.random() < 0.13:
                        self.maze[y][x] = 0

    def find_farthest_open_cell(self, start: Tuple[int, int]) -> Tuple[int, int]:
        """
        Find the farthest open cell from a starting position using BFS.

        :param start: Starting (x, y) coordinates.
        :type start: Tuple[int, int]
        :return: Coordinates of the farthest open cell.
        :rtype: Tuple[int, int]
        """
        from collections import deque

        width, height = self.width, self.height
        visited = [[False] * width for _ in range(height)]
        queue = deque()
        queue.append((start, 0))
        visited[start[1]][start[0]] = True

        farthest = start
        max_dist = 0
        while queue:
            (x, y), dist = queue.popleft()
            if dist > max_dist:
                max_dist = dist
                farthest = (x, y)
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nx, ny = x + dx, y + dy
                if 0 <= nx < width and 0 <= ny < height and self.maze[ny][nx] == 1 and not visited[ny][nx]:
                    visited[ny][nx] = True
                    queue.append(((nx, ny), dist + 1))
        return farthest


class MazeBuilder:
    """
    Builds a 3D maze environment from a 2D maze layout.
    """

    def __init__(self, maze: List[List[int]], cell_size: float, exit_cell: Optional[Tuple[int, int]] = None) -> None:
        """
        Initialize the maze builder.

        :param maze: The 2D maze layout (0 = wall, 1 = path).
        :type maze: List[List[int]]
        :param cell_size: Size of each maze cell in world units.
        :type cell_size: float
        :param exit_cell: Coordinates of the exit cell, if any.
        :type exit_cell: Optional[Tuple[int, int]]
        """
        self.maze = maze
        self.cell_size = cell_size
        self.exit_cell = exit_cell

    def create_wall(self, pos: Tuple[float, float, float], scale: Optional[Tuple[float, float, float]] = None,
                    rotation_y: float = 0) -> None:
        """
        Create a wall entity at the given position.

        :param pos: Position of the wall in world coordinates.
        :type pos: Tuple[float, float, float]
        :param scale: Scale of the wall (default: cube of cell_size with thin depth).
        :type scale: Optional[Tuple[float, float, float]]
        :param rotation_y: Rotation of the wall around Y-axis.
        :type rotation_y: float
        :return: None
        :rtype: None
        """
        if scale is None:
            scale = (self.cell_size, self.cell_size, 0.2)
        Entity(
            model='cube',
            texture=load_texture('wallpaper.jpg'),
            scale=scale,
            rotation_y=rotation_y,
            position=pos,
            collider='box'
        )

    def build(self) -> None:
        """
        Build the maze in the Ursina engine from the maze layout.

        :return: None
        :rtype: None
        """
        width = len(self.maze[0])
        height = len(self.maze)

        # Inner walls
        for y in range(height):
            for x in range(width):
                if self.maze[y][x] == 0:
                    wx = (x - width // 2) * self.cell_size
                    wz = (y - height // 2) * self.cell_size
                    self.create_wall(pos=(wx, self.cell_size / 2, wz))

        exit_x, exit_y = self.exit_cell if self.exit_cell else (None, None)

        # Top & bottom borders
        for x in range(width):
            if not (x == exit_x and 0 == exit_y):
                wx = (x - width // 2) * self.cell_size
                wz = (0 - height // 2) * self.cell_size
                self.create_wall(pos=(wx, self.cell_size / 2, wz))
            if not (x == exit_x and (height - 1) == exit_y):
                wx = (x - width // 2) * self.cell_size
                wz = ((height - 1) - height // 2) * self.cell_size
                self.create_wall(pos=(wx, self.cell_size / 2, wz))

        # Left & right borders
        for y in range(height):
            if not (0 == exit_x and y == exit_y):
                wz = (y - height // 2) * self.cell_size
                wx = (0 - width // 2) * self.cell_size
                self.create_wall(pos=(wx, self.cell_size / 2, wz), scale=(0.2, self.cell_size, self.cell_size))
            if not ((width - 1) == exit_x and y == exit_y):
                wz = (y - height // 2) * self.cell_size
                wx = ((width - 1) - width // 2) * self.cell_size
                self.create_wall(pos=(wx, self.cell_size / 2, wz), scale=(0.2, self.cell_size, self.cell_size))


class Floor:
    """
    Builds the floor of the maze environment.
    """

    def __init__(self, width: int, height: int, cell_size: float) -> None:
        """
        Create the floor grid.

        :param width: Width of the maze in cells.
        :type width: int
        :param height: Height of the maze in cells.
        :type height: int
        :param cell_size: Size of each cell in world units.
        :type cell_size: float
        """
        for z in range(height):
            for x in range(width):
                wx = (x - width // 2) * cell_size
                wz = (z - height // 2) * cell_size
                Entity(
                    model='quad',
                    texture='white_cube',
                    texture_scale=(10, 10),
                    scale=(cell_size, cell_size),
                    rotation_x=90,
                    color=color.gray,
                    position=(wx, 0, wz),
                    collider='box'
                )


class Ceiling:
    """
    Builds the ceiling of the maze environment.
    """

    def __init__(self, width: int, height: int, cell_size: float, ceiling_y: Optional[float] = None) -> None:
        """
        Create the ceiling grid.

        :param width: Width of the maze in cells.
        :type width: int
        :param height: Height of the maze in cells.
        :type height: int
        :param cell_size: Size of each cell in world units.
        :type cell_size: float
        :param ceiling_y: Height of the ceiling (default: equal to cell_size).
        :type ceiling_y: Optional[float]
        """
        if ceiling_y is None:
            ceiling_y = cell_size
        for z in range(height):
            for x in range(width):
                wx = (x - width // 2) * cell_size
                wz = (z - height // 2) * cell_size
                Entity(
                    model='quad',
                    texture=load_texture('ceiling.png'),
                    texture_scale=(10, 10),
                    scale=(cell_size, cell_size),
                    rotation_x=-90,
                    position=(wx, ceiling_y, wz),
                    collider='box'
                )
