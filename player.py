from ursina.prefabs.first_person_controller import FirstPersonController
from ursina import Vec3, camera, time, held_keys
import math
from typing import List


class PlayerController:
    """
    Class responsible for managing the player in the maze, including movement,
    noclip mode, and camera shake effect during walking.
    """

    def __init__(self, maze: List[List[int]], cell_size: int, spawn_cell: tuple[int, int]):
        """
        Initialize the player at the given spawn location.

        :param maze: 2D list representing the maze grid.
        :param cell_size: Size of each maze cell in world units.
        :param spawn_cell: Tuple (x, y) of the starting cell coordinates.
        """
        x, y = spawn_cell
        center_x = (x - len(maze[0]) // 2) * cell_size
        center_z = (y - len(maze) // 2) * cell_size

        # Create the player entity
        self.player: FirstPersonController = FirstPersonController(position=Vec3(center_x, 0, center_z))

        # Adjust player height so that feet are on the ground
        self.player.y = getattr(self.player, 'height', 2) / 2  # Default height=2 if missing
        self.player.camera_pivot.y = 0.8
        self.player.gravity = 0.2
        self.player.cursor.visible = False
        self.player.speed = 12

        # Camera shake effect
        self.walk_time: float = 0
        self.shake_amount: float = 0.05

        # Debug mode toggle
        self.noclip: bool = False

    def toggle_noclip(self) -> None:
        """
        Toggle noclip mode, allowing the player to fly through walls.
        """
        self.noclip = not self.noclip
        if self.noclip:
            self.player.gravity = 0
            self.player.collider = None
        else:
            self.player.gravity = 0.5
            self.player.collider = 'box'

    def update(self) -> None:
        """
        Update the player state:
        - Apply camera shake while walking
        - Handle noclip vertical movement
        """




        moving = abs(self.player.forward) > 0.01 or abs(self.player.right) > 0.01
        if moving:
            self.walk_time += time.dt * 8
        else:
            self.walk_time = 0

        pivot = self.player.camera_pivot
        if moving:
            shake_y = math.sin(self.walk_time) * self.shake_amount
            pivot.y = 0.8 + shake_y
        else:
            pivot.y = 0.8
        # Camera bobbing effect
        if moving:
            shake_y = math.sin(self.walk_time) * self.shake_amount
            camera.y = 1.5 + shake_y
            camera.z = math.sin(self.walk_time * 0.5) * self.shake_amount * 2
        else:
            camera.y = 1.5
            camera.z = 0

        # Noclip flying controls
        if self.noclip:
            speed = 10 * time.dt
            if held_keys['space']:
                self.player.y += speed
            if held_keys['left shift']:
                self.player.y -= speed
