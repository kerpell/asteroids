import pygame as pg
from pygame.math import lerp

class Explosion:
    START_RADIUS = 0
    def __init__(self, pos, color, radius, ttl):
        self._pos = pos
        self._color = color
        self._ttl = ttl # time to live
        self._time_elapsed = 0
        self._radius = self.START_RADIUS
        self._max_radius = radius
        self._alpha = 0

    def update(self, delta):
        if self.has_expired():
            return
        self._time_elapsed += delta
        self._alpha = lerp(255, 0, min(self._time_elapsed / self._ttl, 1))
        self._radius = lerp(self.START_RADIUS, self._max_radius, min(self._time_elapsed / self._ttl, 1))

    def draw(self, screen):
        explosion_surf = pg.Surface((self._max_radius * 2, self._max_radius * 2))
        explosion_surf.set_colorkey((0,0,0))
        pg.draw.circle(explosion_surf, self._color, (self._max_radius, self._max_radius), self._radius)
        explosion_surf.set_alpha(self._alpha)
        screen.blit(explosion_surf, explosion_surf.get_rect(center=self._pos))
        
    def has_expired(self):
        return self._time_elapsed >= self._ttl
