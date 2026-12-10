import math
import pygame
from settings import *


class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 3
        self.rotationAngle = math.radians(45)
        self.turnDirection = 0
        self.walkDirection = 0
        self.moveSpeed = PLAYER_MOVE_SPEED
        self.rotationSpeed = math.radians(200)
        self.stamina = STAMINA_MAX
        self.is_sprinting = False
        self.is_moving = False
        self.sprint_exhausted = False

    def update(self, dt, map, mouse_dx=0, controls_enabled=True, gamepad=None):
        dt = max(0.0, dt)
        keys = pygame.key.get_pressed()
        self.turnDirection = 0
        self.walkDirection = 0
        strafe = 0
        sprint_pressed = False
        if controls_enabled:
            self.turnDirection = int(bool(keys[pygame.K_RIGHT])) - int(bool(keys[pygame.K_LEFT]))
            self.walkDirection = int(bool(keys[pygame.K_w] or keys[pygame.K_UP])) - int(bool(keys[pygame.K_s] or keys[pygame.K_DOWN]))
            strafe = int(bool(keys[pygame.K_d])) - int(bool(keys[pygame.K_a]))
            sprint_pressed = any(keys[k] for k in (
                pygame.K_LSHIFT, pygame.K_RSHIFT,
                pygame.K_LCTRL, pygame.K_RCTRL, pygame.K_SPACE,
            ))
            gamepad_turn = 0.0
            if gamepad is not None:
                self.walkDirection += gamepad.forward
                strafe += gamepad.strafe
                sprint_pressed = sprint_pressed or gamepad.sprint
                gamepad_turn = gamepad.turn * GAMEPAD_LOOK_SPEED * dt
            self.rotationAngle = (
                self.rotationAngle + self.turnDirection * self.rotationSpeed * dt
                + mouse_dx * MOUSE_SENSITIVITY + gamepad_turn
            ) % math.tau

        # Normaliza a diagonal para W+D nao andar mais rapido que W.
        length = math.hypot(self.walkDirection, strafe)
        forward = self.walkDirection / max(1.0, length)
        sideways = strafe / max(1.0, length)
        # Se a stamina acabar no meio do frame, so esse trecho recebe o bonus.
        if self.stamina <= 0.0:
            self.sprint_exhausted = True
        elif not sprint_pressed:
            self.sprint_exhausted = False
        sprint_time = (min(dt, self.stamina / STAMINA_DRAIN_RATE)
                       if sprint_pressed and length and not self.sprint_exhausted else 0.0)
        step = self.moveSpeed * (dt + (PLAYER_SPRINT_MULTIPLIER - 1.0) * sprint_time)
        dx = (math.cos(self.rotationAngle) * forward - math.sin(self.rotationAngle) * sideways) * step
        dy = (math.sin(self.rotationAngle) * forward + math.cos(self.rotationAngle) * sideways) * step
        old_x, old_y = self.x, self.y
        # Passos curtos evitam atravessar uma parede durante um frame lento.
        steps = max(1, math.ceil(math.hypot(dx, dy) / (TILESIZE / 4)))
        for _ in range(steps):
            if not map.has_wall_at(self.x + dx / steps, self.y):
                self.x += dx / steps
            if not map.has_wall_at(self.x, self.y + dy / steps):
                self.y += dy / steps
        self.is_moving = math.hypot(self.x - old_x, self.y - old_y) > 1e-8
        self.is_sprinting = self.is_moving and sprint_time > 0
        if self.is_sprinting:
            self.stamina = max(0.0, self.stamina - STAMINA_DRAIN_RATE * sprint_time)
            if self.stamina <= 1e-8:
                self.stamina = 0.0
                self.sprint_exhausted = True
        elif not self.is_moving:
            self.stamina = min(STAMINA_MAX, self.stamina + STAMINA_REGEN_RATE * dt)
        else:
            # Caminhar recupera lentamente, inclusive apos esgotar a corrida.
            # Depois de esgotar, solte a tecla de corrida antes de correr de novo.
            self.stamina = min(STAMINA_MAX, self.stamina + STAMINA_WALK_REGEN_RATE * dt)

    def render(self, screen):
        pygame.draw.circle(screen, (255, 0, 0), (self.x, self.y), self.radius)
        pygame.draw.line(screen, (0, 0, 255), (self.x, self.y),
                         (self.x + 100 * math.cos(self.rotationAngle),
                          self.y + 100 * math.sin(self.rotationAngle)))
