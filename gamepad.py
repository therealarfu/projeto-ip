"""Entrada padronizada para controles Xbox/PlayStation reconhecidos pelo SDL."""
import math
from dataclasses import dataclass
import pygame
from pygame._sdl2 import controller
from settings import GAMEPAD_DEADZONE


@dataclass
class GamepadState:
    forward: float = 0.0
    strafe: float = 0.0
    turn: float = 0.0
    sprint: bool = False
    confirm: bool = False
    menu_up: bool = False
    menu_down: bool = False


def stick_vector(x, y):
    length = math.hypot(x, y)
    if length <= GAMEPAD_DEADZONE:
        return 0.0, 0.0
    strength = (min(1.0, length) - GAMEPAD_DEADZONE) / (1.0 - GAMEPAD_DEADZONE)
    return x / length * strength, y / length * strength


class Gamepad:
    def __init__(self):
        controller.init()
        self.device = None
        self.previous = GamepadState()
        self.refresh()

    def refresh(self):
        if self.device is not None and self.device.attached():
            return
        if self.device is not None:
            self.device.quit()
        self.device = None
        for index in range(controller.get_count()):
            if controller.is_controller(index):
                self.device = controller.Controller(index)
                break
        self.previous = GamepadState()

    def handle_event(self, event):
        if event.type in (pygame.CONTROLLERDEVICEADDED, pygame.CONTROLLERDEVICEREMOVED):
            self.refresh()

    def read(self):
        d = self.device
        if d is None:
            return GamepadState()
        if not d.attached():
            self.refresh()
            return GamepadState()
        axis = lambda a: max(-1.0, min(1.0, d.get_axis(a) / 32767.0))
        button = lambda b: bool(d.get_button(b))
        x, y = stick_vector(axis(pygame.CONTROLLER_AXIS_LEFTX), axis(pygame.CONTROLLER_AXIS_LEFTY))
        turn, _ = stick_vector(axis(pygame.CONTROLLER_AXIS_RIGHTX), 0.0)
        left = button(pygame.CONTROLLER_BUTTON_DPAD_LEFT)
        right = button(pygame.CONTROLLER_BUTTON_DPAD_RIGHT)
        up = button(pygame.CONTROLLER_BUTTON_DPAD_UP)
        down = button(pygame.CONTROLLER_BUTTON_DPAD_DOWN)
        # Direcional digital tem prioridade quando pressionado.
        if left or right or up or down:
            x, y = float(right) - float(left), float(down) - float(up)
        turn += float(button(pygame.CONTROLLER_BUTTON_B)) - float(button(pygame.CONTROLLER_BUTTON_X))
        return GamepadState(
            forward=-y, strafe=x, turn=max(-1.0, min(1.0, turn)),
            sprint=button(pygame.CONTROLLER_BUTTON_LEFTSHOULDER) or button(pygame.CONTROLLER_BUTTON_RIGHTSHOULDER),
            confirm=button(pygame.CONTROLLER_BUTTON_A) or button(pygame.CONTROLLER_BUTTON_START),
            menu_up=up or y < -0.5, menu_down=down or y > 0.5,
        )

    def menu_events(self, state, enabled=True):
        events = []
        if enabled:
            for attr, key in [('confirm', pygame.K_RETURN), ('menu_up', pygame.K_UP), ('menu_down', pygame.K_DOWN)]:
                if getattr(state, attr) and not getattr(self.previous, attr):
                    events.append(pygame.event.Event(pygame.KEYDOWN, key=key))
        self.previous = state
        return events

    def close(self):
        if self.device is not None:
            self.device.quit()
            self.device = None
