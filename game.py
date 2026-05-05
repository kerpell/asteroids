import pygame
import random
from pygame.math import Vector2 as V2
from pygame.locals import SRCALPHA

from ship import *
from asteroid import *
from explosion import Explosion


# constants
TITLE = "Asteroids"
WIDTH, HEIGHT = 960, 540
CENTER = (WIDTH / 2, HEIGHT / 2)
FPS = 60

MAP_CUTOFF_DIST = 75

ASTEROID_SPAWN_POINTS = [(-MAP_CUTOFF_DIST, -MAP_CUTOFF_DIST), (WIDTH / 2, -MAP_CUTOFF_DIST), (WIDTH + MAP_CUTOFF_DIST, -MAP_CUTOFF_DIST), (-MAP_CUTOFF_DIST, HEIGHT / 2), (WIDTH + MAP_CUTOFF_DIST, HEIGHT / 2), (-MAP_CUTOFF_DIST, HEIGHT + MAP_CUTOFF_DIST), (WIDTH / 2, HEIGHT + MAP_CUTOFF_DIST), (WIDTH + MAP_CUTOFF_DIST, HEIGHT + MAP_CUTOFF_DIST)]
ASTEROID_SPAWN_TIMEOUT_SECONDS = 2

SCORE_TEXT_COLOR = (242, 242, 242)

ASTEROID_EXPLOSION_RADIUS = 200
ASTEROID_EXPLOSION_COLOR = (255, 255, 255)
ASTEROID_EXPLOSION_FADE_TIME = 0.25

SHIP_COLOR = (0, 255, 0)
SHIP_ACCELERATION = 120
SHIP_DECELERATION = 40
SHIP_MAX_SPEED = 200
SHIP_FIRE_TIMEOUT_SECONDS = 1
SHIP_SPAWN_COUNTDOWN_SECONDS = 1

SHIP_EXPLOSION_RADIUS = 200
SHIP_EXPLOSION_COLOR = (255, 149, 0)
SHIP_EXPLOSION_FADE_TIME = 0.25

LASER_SPEED = 500
LASER_COLOR = (255, 0, 0)
LASER_MAX_DISTANCE = 500

SPAWN_EFFECT_RADIUS = 100
SPAWN_EFFECT_COLOR = (0, 0, 255)
SPAWN_EFFECT_FADE_TIME = 0.5

TRAIL_SPAWN_TIMEOUT_SECONDS = 0.1
TRAIL_LIFESPAN_SECONDS = 1
TRAIL_COLOR = (100, 100, 100)
TRAIL_RADIUS = 10

END_OF_ROUND_COUNTDOWN = 1

# helpers
def local_angle_to(v1, v2):
    v1 = V2(v1)
    v2 = V2(v2)
    return V2(v2.x - v1.x, v2.y - v1.y).as_polar()[1]

def asteroid_out_of_bounds(asteroid):
    pos = asteroid.get_pos()
    return pos.x <= -MAP_CUTOFF_DIST or WIDTH + MAP_CUTOFF_DIST <= pos.x  or pos.y <= -MAP_CUTOFF_DIST or HEIGHT + MAP_CUTOFF_DIST <= pos.y

def spawn_asteroid():
    random_spawn_point = random.choice(ASTEROID_SPAWN_POINTS)
    angle_to_center = local_angle_to(random_spawn_point, CENTER)
    shoot_angle = angle_to_center + random.randrange(-20, 20)
    return Asteroid(random.randrange(30, 60), 'gray', random_spawn_point, 80, shoot_angle)

# setup
pygame.init()
pygame.display.set_caption(TITLE)
screen = pygame.display.set_mode((WIDTH, HEIGHT), SRCALPHA)
clk = pygame.time.Clock()
quit_game = False
frame_time = 0

beams = []
ship = Ship(SHIP_COLOR, CENTER, SHIP_ACCELERATION, SHIP_DECELERATION, SHIP_MAX_SPEED, SHIP_FIRE_TIMEOUT_SECONDS, LASER_COLOR, LASER_SPEED, LASER_MAX_DISTANCE)

ship_spawn_countdown = SHIP_SPAWN_COUNTDOWN_SECONDS

trail = []
explosions = []
asteroids = []
asteroid_spawn_cooldown = ASTEROID_SPAWN_TIMEOUT_SECONDS
end_of_round_countdown = END_OF_ROUND_COUNTDOWN
round_over = False

score = 0
hiscore = 0
score_font = pygame.font.Font("score_font.ttf", 16)

speed_multiplier = 1

trail_spawn_timeout = TRAIL_SPAWN_TIMEOUT_SECONDS

# game loop
while not quit_game:
    # input
    for event in pygame.event.get():
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            quit_game = True

    if not round_over:
        pressed_keys = pygame.key.get_pressed()

        if pressed_keys[pygame.K_UP]:
            ship.thruster_on()

        if not pressed_keys[pygame.K_UP]:
            ship.thruster_off()
        
        if pressed_keys[pygame.K_RIGHT]:
            ship.rotate_right()

        if pressed_keys[pygame.K_LEFT]:
            ship.rotate_left()

        if pressed_keys[pygame.K_SPACE]:
            beam = ship.fire()
            if beam:
                beams.append(beam)
    
    # update
    beams = list(filter(lambda b : not b.has_expired(), beams))
    explosions = list(filter(lambda e : not e.has_expired(), explosions))
    trail = list(filter(lambda t : not t.has_expired(), trail))
    asteroids = list(filter(lambda a : not asteroid_out_of_bounds(a), asteroids))

    if not round_over and asteroid_spawn_cooldown <= 0 :
        asteroids.append(spawn_asteroid())
        asteroid_spawn_cooldown = ASTEROID_SPAWN_TIMEOUT_SECONDS

    if not round_over:
        ship.update(frame_time)

    if round_over and len(asteroids) <= 0:
        ship_spawn_countdown -= frame_time

    if round_over and len(asteroids) > 0:
        if end_of_round_countdown <= 0:
            speed_multiplier = 4
        else:
            end_of_round_countdown -= frame_time
    else:
        speed_multiplier = 1

    if round_over and ship_spawn_countdown <= 0:
        round_over = False
        if hiscore < score:
            hiscore = score
        end_of_round_countdown = END_OF_ROUND_COUNTDOWN
        score = 0
        ship_spawn_countdown = SHIP_SPAWN_COUNTDOWN_SECONDS
        ship = Ship(SHIP_COLOR, CENTER, SHIP_ACCELERATION, SHIP_DECELERATION, SHIP_MAX_SPEED, SHIP_FIRE_TIMEOUT_SECONDS, LASER_COLOR, LASER_SPEED, LASER_MAX_DISTANCE)
        explosions.append(Explosion(ship.get_pos(), SPAWN_EFFECT_COLOR, SPAWN_EFFECT_RADIUS, SPAWN_EFFECT_FADE_TIME))

    if ship.is_thruster_on() and trail_spawn_timeout <= 0 and not round_over:
        trail.append(Explosion(ship.get_pos(), TRAIL_COLOR, TRAIL_RADIUS, TRAIL_LIFESPAN_SECONDS))
        trail_spawn_timeout = TRAIL_SPAWN_TIMEOUT_SECONDS
    else:
        trail_spawn_timeout -= frame_time
        
    ''' wrap around '''
    ship_x, ship_y = ship.get_pos()
    ship.set_pos((ship_x % (WIDTH + 15), ship_y % (HEIGHT + 15)))

    for ast in asteroids.copy():
        for beam in beams:
            if not beam.has_expired() and ast.collided(beam.get_pos()):
                beam.set_expired(True)
                asteroids.remove(ast)
                asteroids.extend(ast.fragment(random.randrange(2, 5)))
                explosions.append(Explosion(ast.get_pos(), ASTEROID_EXPLOSION_COLOR, ASTEROID_EXPLOSION_RADIUS, ASTEROID_EXPLOSION_FADE_TIME))
                score += 25
                break

        if not round_over and ast.collided(ship.get_pos()):
            round_over = True
            asteroids.remove(ast)
            asteroids.extend(ast.fragment(random.randrange(2, 4)))
            explosions.append(Explosion(ast.get_pos(), ASTEROID_EXPLOSION_COLOR, ASTEROID_EXPLOSION_RADIUS, ASTEROID_EXPLOSION_FADE_TIME))
            explosions.append(Explosion(ship.get_pos(), SHIP_EXPLOSION_COLOR, SHIP_EXPLOSION_RADIUS, SHIP_EXPLOSION_FADE_TIME))

    for beam in beams:
        beam.update(frame_time)
    
    for asteroid in asteroids:
        asteroid.update(frame_time)

    for t in trail:
        t.update(frame_time)
    
    for e in explosions:
        e.update(frame_time)

    score_surf = score_font.render(f"SCORE {score}", False, SCORE_TEXT_COLOR)
    hiscore_surf = score_font.render(f"HI-SCORE {hiscore}", False, SCORE_TEXT_COLOR)

    # draw
    screen.fill("black")

    for t in trail:
        t.draw(screen)
    
    if not round_over:
        ship.draw(screen)
    
    for beam in beams:
        beam.draw(screen)

    for asteroid in asteroids:
        asteroid.draw(screen)

    for e in explosions:
        e.draw(screen)

    screen.blit(score_surf, score_surf.get_rect(topleft=(10, 10)))
    if hiscore > 0:
        screen.blit(hiscore_surf, hiscore_surf.get_rect(topright=(WIDTH - 10, 10)))
     
    pygame.display.flip()
    
    frame_time = (clk.tick(FPS) / 1000) * speed_multiplier
    asteroid_spawn_cooldown -= frame_time
    
pygame.quit()
