import pygame
from pygame.math import Vector2 as V2
from random import randrange

class Asteroid:
    MIN_DIAMETER = 10
    
    def __init__(self, diameter, color, pos, speed, angle):
        self._diameter = diameter
        self._color = color
        self._pos = V2(pos)
        self._vel = V2(1, 0).rotate(angle) * speed
        self._body = []
        self._collision_radius = float('-INF')
        self._create_body()

    def update(self, delta):
        self._pos += self._vel * delta
        self._body = list(map(lambda v : v + self._vel * delta, self._body))

    def draw(self, screen):
        pygame.draw.lines(screen, self._color, True, self._body)

    def collided(self, point):
        return V2(point).distance_to(self._pos) <= self._collision_radius 
    
    def fragment(self, num_fragments):
        if num_fragments < 2:
            raise ValueError('Number of fragments should be at least 2')

        fragments = []
        frag_diameter = self._diameter / (num_fragments * .66)
        frag_angle_inc = 360 / num_fragments
        max_deviation = int(frag_angle_inc / 2)

        if frag_diameter < self.MIN_DIAMETER:
            return []
        
        for i in range(num_fragments):
            deviation = randrange(-max_deviation, max_deviation)
            fragments.append(Asteroid(frag_diameter, self._color, self._pos, self._vel.magnitude(), (frag_angle_inc * i) + deviation))

        return fragments

    def get_pos(self):
        return self._pos

    def _create_body(self):
        num_spokes = 8
        min_len = int(self._diameter * 0.33)
        max_len = int(self._diameter)
        angle_inc = 360 / num_spokes
        unit_vec = V2(1, 0)
        body = []
        for i in range(num_spokes):
            random_radius = randrange(min_len, max_len)
            if random_radius > self._collision_radius:
                self._collision_radius = random_radius
            
            spoke = unit_vec.rotate(angle_inc * i) * random_radius + self._pos
            body.append(spoke)
        
        self._body = body
