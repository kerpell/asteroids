import pygame
from pygame.math import Vector2 as V2

class LaserBeam:
    MAX_LENGTH = 20
    WIDTH = 2
    
    def __init__(self, pos, angle, speed, color, max_range):
        self._pos = V2(pos)
        self._angle = angle
        self._heading = V2(1, 0).rotate(angle)
        self._speed = speed
        self._max_range = max_range
        self._color = color
        self._length = 0
        self._distance_travelled = 0
        self._expired = False
        
    def update(self, delta):
        if self._distance_travelled < self._max_range:
            displacement = min(delta * self._speed, self._max_range - self._distance_travelled)

            self._pos += self._heading * displacement
            self._distance_travelled += displacement
            self._length = min(self._distance_travelled, LaserBeam.MAX_LENGTH)
        elif self._length > 0:
            shrink_rate = delta * self._speed
            self._length -= shrink_rate
        else:
            self._length = 0
            self._expired = True
    
    def draw(self, screen):
        if not self._expired:
            tail = self._pos + (-self._heading * self._length)
            pygame.draw.line(screen, self._color, self._pos, tail, LaserBeam.WIDTH)

    def get_pos(self):
        return self._pos
    
    def has_expired(self):
        return self._expired

    def set_expired(self, expired):
        self._expired = expired
