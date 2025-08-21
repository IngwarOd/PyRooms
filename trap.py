from ursina import Entity, color, Vec3


class Trap:
    """
    Represents a trap or wire entity in the maze.

    :param pos: Position of the trap in the 3D world.
    :type pos: Vec3
    :param cell_size: Size of the maze cell, used to scale the trap.
    :type cell_size: float
    :param trap_type: Type of the trap ('trap' or 'wire').
    :type trap_type: str
    """

    def __init__(self, pos: Vec3, cell_size: float, trap_type: str = 'trap') -> None:
        color_map = {'trap': color.red, 'wire': color.blue}

        scale = (
            (cell_size * 0.5, 0.1, cell_size * 0.5)
            if trap_type == 'trap'
            else (cell_size * 0.8, 0.02, cell_size * 0.1)
        )

        self.entity: Entity = Entity(
            model='cube',
            color=color_map.get(trap_type, color.clear),
            position=pos + Vec3(0, 0.05, 0),
            scale=scale,
            collider='box',  # <-- box collider!
            visible=False
        )

        self.type: str = trap_type