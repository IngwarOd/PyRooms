class GameSettings:
    """
    Class containing configuration settings for the maze game.
    Defines maze size, cell size, and wall height.
    """

    def __init__(self) -> None:
        """
        Initialize default game settings.

        :ivar maze_width: Width of the maze in cells.
        :vartype maze_width: int
        :ivar maze_height: Height of the maze in cells.
        :vartype maze_height: int
        :ivar cell_size: Size of each cell (used for walls, doors, spacing).
        :vartype cell_size: float
        :ivar wall_height: Height of walls, doors, and ceiling.
        :vartype wall_height: float
        """
        self.maze_width: int = 31
        self.maze_height: int = 31
        self.cell_size: float = 4.8    # Cell size = wall and door width
        self.wall_height: float = 4.8  # Wall, door, ceiling, lamp height
