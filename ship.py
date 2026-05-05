import pygame
from laserbeam import LaserBeam
from pygame.math import lerp, Vector2 as V2

class Ship:
    def __init__(self, color, pos, acceleration, deceleration, max_speed, fire_timeout, laser_color, laser_speed, laser_max_distance):
        self._color = color
        self._pos = V2(pos)
        self._acceleration = acceleration
        self._deceleration = deceleration
        self._max_speed = max_speed
        self._fire_timeout = fire_timeout
        self._vel = V2(0, 0)
        self._vel_normal = V2(0, 0)
        self._heading = V2(0, -1)
        self._thruster_on = False
        self._fire_timeout_elapsed = 0
        self._can_fire = True
        self._body = None
        self._update_shape()

        self._laser_color = laser_color
        self._laser_speed = laser_speed
        self._laser_max_distance = laser_max_distance
        
    def draw(self, screen):
        pygame.draw.lines(screen, self._color, True, self._body)

    def fire(self):
        if self._can_fire:
            self._can_fire = False
            self._fire_timeout_elapsed = 0
            ship_angle = V2(1, 0).angle_to(self.get_heading())
            ship_head = self.get_head()
            return LaserBeam(ship_head, ship_angle, self._laser_speed, self._laser_color, self._laser_max_distance)

        return None
        
    def thruster_on(self):
        self._thruster_on = True

    def thruster_off(self):
        self._thruster_on = False

    def is_thruster_on(self):
        return self._thruster_on

    def rotate_right(self):
        self._heading.rotate_ip(5)

    def rotate_left(self):
        self._heading.rotate_ip(-5)

    def update(self, delta):
        if self._thruster_on:
            self._vel += self._heading * self._acceleration * delta
            self._vel_normal = self._vel.normalize()
        elif self._vel.length_squared() > 0 and self._vel.normalize() == self._vel_normal:
            self._vel -= self._vel_normal * self._deceleration * delta
        else:
            self._vel.x = 0
            self._vel.y = 0

        if self._vel.length_squared() > 0:
            self._vel.clamp_magnitude_ip(self._max_speed)
        
        self._pos += self._vel * delta
        self._update_shape()

        if not self._can_fire:
            self._fire_timeout_elapsed += delta

            if self._fire_timeout_elapsed >= self._fire_timeout:
                self._can_fire = True
                
    def get_pos(self):
        return self._pos

    def set_pos(self, pos):
        self._pos = V2(pos)
    
    def get_heading(self):
        return self._heading

    def get_head(self):
        return self._body[0]
    
    def _update_shape(self):
        head = (self._heading * 15)
        right_wing = self._heading.rotate(120) * 10
        left_wing = self._heading.rotate(-120) * 10
        self._body = (head + self._pos, right_wing + self._pos, left_wing + self._pos)

        
