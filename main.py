from ursina import *
import time
from typing import Optional, List, Tuple
import random
from settings import GameSettings
from databasemg import DatabaseManager
from maze import MazeGenerator, MazeBuilder, Floor, Ceiling
from lighting import Lighting
from player import PlayerController
from trap import Trap
from exit_door import ExitDoor


FONT_PATH = "assets/fonts/VCR_OSD_MONO_1.001.ttf"        # тоже на будущее
app = Ursina()

DIFFICULTY_SETTINGS = {
    'easy': {'label': 'Easy (2 minutes)', 'time_limit': 120, 'table': 'records_easy'},
    'medium': {'label': 'Medium (1 minute)', 'time_limit': 60, 'table': 'records_medium'},
    'hard': {'label': 'Hard (30 sec)', 'time_limit': 30, 'table': 'records_hard'},
}

class MainGame(Entity):
    def __init__(self) -> None:
        super().__init__()
        self.interact_hint = None

        self._use_pressed = False
        self.settings: GameSettings = GameSettings()
        self.difficulty = 'medium'
        self.db: Optional[DatabaseManager] = None
        self.generator: MazeGenerator = MazeGenerator(self.settings.maze_width, self.settings.maze_height)
        self.player_controller: Optional[PlayerController] = None

        self.exit_door: Optional[Entity] = None
        self.monster: Optional[Entity] = None
        self.door_opened: bool = False
        self.door_event_timer: float = 0.0

        window.title = 'Backrooms Maze'
        self.game_over: bool = False
        self.game_over_text: Optional[Text] = None
        self.close_timer: float = 0.0

        window.borderless = False
        window.fullscreen = False
        window.exit_button.visible = False
        window.fps_counter.enabled = True

        self.start_time: float = 0.0
        self.spawn_cell: Optional[Tuple[int, int]] = None
        self.exit_cell: Optional[Tuple[int, int]] = None

        self.time_limit: float = 60.0
        self.timer_text: Optional[Text] = None

        self.traps: List[Trap] = []

        self.show_menu()
        self.exit_duration = None

        self.pause_menu_bg = None
        self.pause_buttons = []
        self.is_paused = False
        self.pause_start_time = 0.0
        self.pause_total = 0.0

    def open_pause_menu(self):
        if self.is_paused:
            return
        self.is_paused = True
        self.pause_start_time = time.time()
        mouse.locked = False
        mouse.visible = True
        self.pause_menu_bg = Entity(model='quad', scale=30, color=color.black33, z=10)
        btn_resume = Button(text='Resume', scale=(0.35, 0.1), y=0.1, color=color.azure, font=FONT_PATH)
        btn_quit = Button(text='Exit', scale=(0.35, 0.1), y=-0.1, color=color.red, font=FONT_PATH)
        btn_resume.on_click = self.close_pause_menu
        btn_quit.on_click = self.quit
        self.pause_buttons = [btn_resume, btn_quit]

    def close_pause_menu(self):
        if not self.is_paused:
            return
        self.is_paused = False
        pause_duration = time.time() - self.pause_start_time
        self.pause_total += pause_duration
        mouse.locked = True
        mouse.visible = False
        destroy(self.pause_menu_bg)
        for btn in self.pause_buttons:
            destroy(btn)
        self.pause_buttons.clear()

    def show_menu(self) -> None:
        def start_game(difficulty_key: str) -> None:
            destroy(menu_bg)
            for btn in buttons:
                destroy(btn)
            destroy(exit_btn)
            destroy(best_text)
            self.difficulty = difficulty_key
            self.time_limit = DIFFICULTY_SETTINGS[difficulty_key]['time_limit']
            self.db = DatabaseManager(DIFFICULTY_SETTINGS[difficulty_key]['table'])
            self.start_game()

        def exit_game():
            destroy(menu_bg)
            for btn in buttons:
                destroy(btn)
            destroy(exit_btn)
            destroy(best_text)
            if self.db:
                self.db.increment_exit_count()
            application.quit()

        menu_bg = Entity(model='quad', scale=30, color=color.black66)
        buttons = []
        y = 0.2
        for key, settings in DIFFICULTY_SETTINGS.items():
            btn = Button(text=settings['label'], scale=(0.35, 0.1), y=y,
                         color=color.azure if key == 'easy' else (color.orange if key == 'medium' else color.red),
                         font=FONT_PATH)
            btn.on_click = lambda k=key: start_game(k)
            buttons.append(btn)
            y -= 0.15

        exit_btn = Button(
            text='Exit',
            scale=(0.35, 0.1),
            y=y - 0.05,
            color=color.gray,
            font=FONT_PATH
        )
        exit_btn.on_click = exit_game

        best_time = None
        for key in ['easy', 'medium', 'hard']:
            db = DatabaseManager(DIFFICULTY_SETTINGS[key]['table'])
            t = db.get_best_time()
            if t is not None and (best_time is None or t < best_time):
                best_time = t
            db.close()

        best_text = Text(
            text=f'Best time: {best_time:.2f}s' if best_time is not None else 'No records yet',
            y=0.35,
            origin=(0, 0),
            font=FONT_PATH
        )

    def start_game(self) -> None:
        cell_size = self.settings.cell_size
        wall_height = self.settings.wall_height

        self.generator = MazeGenerator(self.settings.maze_width, self.settings.maze_height)
        self.generator.generate()
        self.spawn_cell = self.generator.start
        self.exit_cell = self.generator.exit

        Floor(self.settings.maze_width, self.settings.maze_height, cell_size)
        Ceiling(self.settings.maze_width, self.settings.maze_height, cell_size, ceiling_y=wall_height)
        MazeBuilder(self.generator.maze, cell_size, exit_cell=self.exit_cell).build()
        Lighting(self.generator.maze, cell_size, ceiling_y=wall_height)

        ex, ey = self.exit_cell
        wx = (ex - self.settings.maze_width // 2) * cell_size
        wz = (ey - self.settings.maze_height // 2) * cell_size
        self.exit_position = Vec3(wx, 0, wz)
        self.exit_door = ExitDoor(
            position=self.exit_position,
            scale=(cell_size * 0.45, wall_height * 0.45, 0.7),
            on_exit_callback=self.on_exit_door_opened
        )

        Audio('lampbuzz.mp3', loop=True, autoplay=True)
        self.player_controller = PlayerController(self.generator.maze, cell_size, self.spawn_cell)

        self.start_time = time.time()
        self.game_over = False
        self.door_opened = False

        if self.timer_text:
            destroy(self.timer_text)
        self.timer_text = Text(
            text='',
            position=(0, 0),
            origin=(0, 0),
            scale=3,
            color=color.red,
            background=False,
            font=FONT_PATH
        )

        self.traps = []
        trap_count = 5
        placed = 0
        maze = self.generator.maze
        width = self.settings.maze_width
        height = self.settings.maze_height
        while placed < trap_count:
            tx = random.randint(1, width - 2)
            ty = random.randint(1, height - 2)
            if maze[ty][tx] == 1 and (tx, ty) != self.spawn_cell and (tx, ty) != self.exit_cell:
                wx = (tx - width // 2) * cell_size
                wz = (ty - height // 2) * cell_size
                trap = Trap(pos=Vec3(wx, 0, wz), cell_size=cell_size, trap_type='trap')
                trap.entity.visible = True
                self.traps.append(trap)
                placed += 1

        print("SPAWN_CELL OPEN?", maze[self.spawn_cell[1]][self.spawn_cell[0]])
        print("PLAYER Y:", self.player_controller.player.y)
        print("SPAWN_CELL =", self.spawn_cell)
        print("EXIT_CELL =", self.exit_cell)
        print("PLAYER POS =", self.player_controller.player.position)
        print("DOOR POS =", self.exit_door.position)

    def on_exit_door_opened(self):
        if self.db:
            duration = time.time() - self.start_time
            self.db.save_record(duration)
        self.show_game_over(f'Victory!\nTime: {duration:.2f} sec')

    def update(self) -> None:
        if self.game_over:
            if held_keys['enter'] or held_keys['escape']:
                self.quit()
            return
        if self.is_paused:
            if self.timer_text:
                self.timer_text.text = "Pause"
            return

        if hasattr(self.player_controller, 'player'):
            player = self.player_controller.player
            if player.y < -8:
                self.quit()
                return

        if self.player_controller and not self.game_over:
            self.player_controller.update()
            player_pos = self.player_controller.player.position

            on_trap = False
            for trap in self.traps:
                trap_pos = trap.entity.position
                if distance(player_pos, trap_pos) < self.settings.cell_size * 0.5:
                    on_trap = True
                    break
            if on_trap:
                self.player_controller.player.speed = 0.75
            else:
                self.player_controller.player.speed = 12

            elapsed = time.time() - self.start_time - self.pause_total
            remaining = max(0, self.time_limit - elapsed)
            if self.timer_text:
                self.timer_text.text = f"Time left: {remaining:.1f} s"
            if remaining <= 0:
                self.show_game_over('Time is up :(')
                invoke(self.quit, delay=2)
                return

        if self.exit_door:
            self.exit_door.update()
        if self.exit_door and not self.exit_door.is_open and self.player_controller and hasattr(self.player_controller,
                                                                                                'player'):
            player_pos = self.player_controller.player.position
            door_pos = self.exit_door.position
            dist = distance(player_pos, door_pos)
            if dist < 3:
                # показываем подсказку
                if not self.interact_hint:
                    self.interact_hint = Text(
                        text="To interact - press E",
                        position=(0, 0.25),  # чуть выше центра
                        origin=(0, 0),
                        scale=2,
                        color=color.yellow,
                        background=True,
                        font=FONT_PATH  # если используете кастомный шрифт
                    )
                self.interact_hint.enabled = True
                if held_keys['e'] and not self._use_pressed:
                    self._use_pressed = True
                    self.exit_door.open()
                    if self.db:
                        self._use_pressed = True
                        duration = time.time() - self.start_time
                        self.db.save_record(duration)
                        self.show_game_over(f'Victory!\nTime: {duration:.2f} sec')
                        invoke(self.quit, delay=1)
                        self.exit_door.open()
                        self.exit_duration = time.time() - self.start_time
                elif not held_keys['e']:
                    self._use_pressed = False
            else:
                # прячем подсказку, если игрок далеко
                if self.interact_hint:
                    self.interact_hint.enabled = False

    def show_game_over(self, msg: str) -> None:
        self.game_over = True
        self.close_timer = time.time()
        if self.game_over_text:
            destroy(self.game_over_text)
        self.game_over_text = Text(
            text=msg + "\nPress Enter or Escape to exit",
            position=(0, 0.2),
            origin=(0, 0),
            scale=2,
            color=color.red,
            background=True,
            font=FONT_PATH
        )

    def quit(self) -> None:
        if self.db:
            self.db.close()
        application.quit()

game = MainGame()

def update() -> None:
    game.update()
    if held_keys['escape'] and not hasattr(game, '_esc_pressed'):
        game._esc_pressed = True
        if not game.is_paused:
            game.open_pause_menu()
        elif game.is_paused:
            game.close_pause_menu()
    elif not held_keys['escape']:
        if hasattr(game, '_esc_pressed'):
            del game._esc_pressed
    if game.is_paused:
        return

    if game.game_over and (held_keys['enter'] or held_keys['escape']):
        game.quit()
    if game.player_controller and hasattr(game.player_controller, 'player'):
        if held_keys['n']:
            if not hasattr(game.player_controller, '_noclip_pressed') or not game.player_controller._noclip_pressed:
                game.player_controller.toggle_noclip()
                game.player_controller._noclip_pressed = True
        else:
            if hasattr(game.player_controller, '_noclip_pressed'):
                game.player_controller._noclip_pressed = False

window.fullscreen = False
app.run()