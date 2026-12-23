import pygame
import random
import os
from ObjectManager import Background as BG
from ObjectManager import Object as OBJ
import sys

pygame.init()

IMAGE_DIR = 'Images'

class DinoGame:
    def __init__(self, difficulty):
        self.screen = pygame.display.set_mode((900, 300)) 

        self.backround = BG()
        self.difficulty = difficulty
        self.Obj = OBJ(difficulty=self.difficulty)
        

        self.dinosaur = None
        self.cactus = None
        self.bird = None
        self.obstacles = []
        

        self.clock = pygame.time.Clock()


        self.point = 0
        self.count_cadr = 0
        self.text = pygame.font.SysFont('arial', 24)

        self.is_playing = True 

    def playing(self, action, playing, is_training):
        self.count_cadr += 1 
        if self.is_playing:
            if self.count_cadr % 10 == 0:
                self.point += 1

        if is_training:
            self.point += 0.01

        self.screen.fill((180, 180, 180)) 

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
        self.backround.move_background(self.screen)
        self.dinosaur, self.obstacles = self.Obj.move_object(self.screen, action=action)

        # Проверка столкновения со всеми кактусами и птицами
        if self.dinosaur and self.is_playing:
            for obs_rect in self.obstacles:
                if self.dinosaur.colliderect(obs_rect):
                    self.is_playing = False
                    break
                    
                

        
        
        text_surface = self.text.render(f"Points: {self.point:.2f}", True, (255, 255, 255)) 
        self.screen.blit(text_surface, (10, 10))

        pygame.display.flip()
        self.clock.tick(60)

    def reset(self):
        self.Obj = OBJ(difficulty=self.difficulty)  
        self.backround = BG()
        self.dinosaur = self.Obj.rect_dinosaur 
        self.point = 0
        self.count_cadr = 0
        self.is_playing = True
        self.obstacles = []
        

    def get_result(self):
        dino_y = 180
        if self.dinosaur is not None:
            dino_y = self.dinosaur.y
        return {

            'point': self.point if self.is_playing else self.point - 10,
            'objects coordinate': [(obstacle.x, obstacle.y) for obstacle in self.obstacles],
            'dinosaur coordinate': dino_y,
            'number of objects': len(self.obstacles),
            'alive': self.is_playing

               }



            




