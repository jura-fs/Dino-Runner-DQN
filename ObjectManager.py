import pygame
import os
import random
IMAGE_DIR = 'Images'

class Background:
    def __init__(self):
        self.sprite_cloud = pygame.transform.scale(pygame.image.load(os.path.join(IMAGE_DIR, 'cloud.png')), (80, 80))
        self.sprite_road = pygame.transform.scale(pygame.image.load(os.path.join(IMAGE_DIR, 'road.png')), (900, 50))
        self.cloud_X = 940
        self.cloud_Y = 100
        self.road_X = 0
        self.road_Y = 250

    def move_background(self, screen):
        self.road_X -= 5
        
        if self.road_X <= -900:         
            self.road_X = 0

        
        screen.blit(self.sprite_road, (self.road_X, self.road_Y))
        screen.blit(self.sprite_road, (self.road_X + 900, self.road_Y))

        self.cloud_X -= 1

        if self.cloud_X <= -100:   
            self.cloud_X = 920
            self.cloud_Y = random.randint(300, 400)

        screen.blit(self.sprite_cloud, (self.cloud_X, self.cloud_Y))
        

        

        
class Object:
    def __init__(self, difficulty):
        self.rect_size = difficulty

        self.sprite_dinosaur = pygame.transform.scale(
            pygame.image.load(os.path.join(IMAGE_DIR, 'dinosaur.png')), (80, 80)
        )
        self.rect_dinosaur = pygame.Rect(150, 180, 60, 60)

        self.bird_frames = [
            pygame.transform.scale(pygame.image.load(os.path.join(IMAGE_DIR, 'bird_1.png')), (80, 47)),
            pygame.transform.scale(pygame.image.load(os.path.join(IMAGE_DIR, 'bird_2.png')), (80, 47)),
        ]

        self.little_cactus_img = pygame.transform.scale(
            pygame.image.load(os.path.join(IMAGE_DIR, 'little cactus.png')), (52, 52)
        )
        self.big_cactus_img = pygame.transform.scale(
            pygame.image.load(os.path.join(IMAGE_DIR, 'cactus.png')), (56, 72)
        )

        
        self.obstacles = []

        # Прыжок
        self.jump = False
        self.jump_frame = 0

        # Появление объектов
        self.spawn_timer = 0
        self.can_spawn_bird = False
        self.spawn_timer = 0

        # Анимация птицы
        self.bird_frame_index = 0
        self.bird_anim_counter = 0
        self.BIRD_ANIM_SPEED = 8

    def move_object(self, screen, action):
        # Прыжок динозавра 
        if action == 0 and not self.jump:
            self.jump = True

        if self.jump:
            self.jump_frame += 1
            if 0 < self.jump_frame <= 25:
                self.rect_dinosaur.y -= 6
            elif 20 < self.jump_frame <= 50:
                self.rect_dinosaur.y += 6
            else:
                self.jump_frame = 0
                self.jump = False
                self.rect_dinosaur.y = 180  

        # Рисуем динозавра
        screen.blit(self.sprite_dinosaur, self.rect_dinosaur)
        pygame.draw.rect(screen, (255, 0, 0), self.rect_dinosaur, 2)

        # Движение препятствий 
        for obstacle in self.obstacles[:]:
            sprite, rect = obstacle
            rect.x -= 4  

            if rect.right < 0:
                self.obstacles.remove(obstacle)
            else:
                # Анимация птицы
                if sprite is self.bird_frames:  
                    self.bird_anim_counter += 1
                    if self.bird_anim_counter >= self.BIRD_ANIM_SPEED:
                        self.bird_anim_counter = 0
                        self.bird_frame_index = (self.bird_frame_index + 1) % 2
                    screen.blit(self.bird_frames[self.bird_frame_index], rect)
                else:
                    screen.blit(sprite, rect)

            pygame.draw.rect(screen, (255, 0, 0), rect, 2)

        # Появление препятствий 
        self.spawn_timer += 1
        if self.spawn_timer > 800:
            self.can_spawn_bird = True

        if self.spawn_timer > 120:
            if self.spawn_timer % 210 == 0:  
                if self.can_spawn_bird and random.randint(0, 4) == 0:
                    # Птица
                    bird_rect = pygame.Rect(950, random.choice([90, 130, 170]), (80 * self.rect_size), (47 * self.rect_size))
                    self.obstacles.append([self.bird_frames, bird_rect])
                else:
                    # Кактус
                    if random.randint(0, 1) == 0:
                        cactus_rect = pygame.Rect(950, 200, (42 * self.rect_size), (52 * self.rect_size))
                        self.obstacles.append([self.little_cactus_img, cactus_rect])
                    else:
                        cactus_rect = pygame.Rect(950, 190, (46 * self.rect_size), (72 * self.rect_size))
                        self.obstacles.append([self.big_cactus_img, cactus_rect])

        obstacle_rects = [obs[1] for obs in self.obstacles]
        return self.rect_dinosaur, obstacle_rects