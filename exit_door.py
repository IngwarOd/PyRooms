from ursina import Entity, time, application, color
from typing import Optional, Tuple
class ExitDoor(Entity):
    """
    A door entity representing the exit from the maze.

    The door can be opened with an animation and, when fully opened,
    triggers the game exit event.
    """

    def __init__(
        self,
        position: Tuple[float, float, float],
        scale: Tuple[float, float, float],
        model_path: Optional[str] = None,
        texture_path: Optional[str] = None,
        on_exit_callback=None
    ) -> None:
        """
        Initialize the exit door entity.

        :param position: Position of the door in the world (x, y, z).
        :type position: Tuple[float, float, float]
        :param scale: Scale of the door in the world (x, y, z).
        :type scale: Tuple[float, float, float]
        :param model_path: Optional custom path to the door model file. Defaults to None.
        :type model_path: Optional[str]
        :param texture_path: Optional path to the texture for the door. Defaults to None.
        :type texture_path: Optional[str]
        :return: None
        :rtype: None
        """
        super().__init__(
            model=model_path or 'models/door.glb',
            position=position,
            scale=scale,
            color=color.light_gray,
            collider='box'
        )
        self.is_open: bool = False
        self.anim_time: float = 0.0
        self.anim_duration: float = 0.7
        self._start_rot: float = self.rotation_y
        self._target_rot: float = self.rotation_y + 90
        self.on_exit_callback = on_exit_callback


    def open(self) -> None:
        """
        Start opening the door if it is not already open.

        :return: None
        :rtype: None
        """
        if not self.is_open:
            self.is_open = True
            self.anim_time = 0

    def update(self) -> None:
        """
        Update the door animation. If the door is opening, smoothly rotates
        it until fully open. When fully opened, calls :meth:`on_exit`.

        :return: None
        :rtype: None
        """
        if self.is_open and self.anim_time < self.anim_duration:
            self.anim_time += time.dt
            t: float = min(self.anim_time / self.anim_duration, 1)
            self.rotation_y = self._start_rot + t * (self._target_rot - self._start_rot)
            if t == 1:
                self.on_exit()

    def on_exit(self) -> None:
        print("You escaped the maze!")
        if self.on_exit_callback:
            self.on_exit_callback()
        # application.quit()
