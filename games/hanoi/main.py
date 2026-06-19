import sys
import os
import pygame
current_dir = os.path.dirname(__file__)
sys.path.append(current_dir)

from settings import WIDTH, HEIGHT, FPS, TITLE, DEFAULT_DISKS
from game.state import GameState
from game.renderer import Renderer
from game.input_handler import InputHandler


def main():
    pygame.init()

    music_path = os.path.join(current_dir, "assets", "sounds", "interstellar.mp3")

    try:
        pygame.mixer.init()
        if os.path.exists(music_path):
            pygame.mixer.music.load(music_path)
            pygame.mixer.music.set_volume(0.5)
            pygame.mixer.music.play(-1)  
        else:
            print("Music not found:", music_path)
    except Exception as e:
        print("Music error:", e)

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)

    clock = pygame.time.Clock()

    renderer = Renderer(screen)
    input_handler = InputHandler(renderer)

    game_state = GameState(DEFAULT_DISKS)

    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                input_handler.handle_event(game_state, event)

        renderer.draw(game_state)
        pygame.display.flip()
        clock.tick(FPS)

    try:
        pygame.mixer.music.stop()
    except:
        pass

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        import traceback
        print("ERROR:", e)
        traceback.print_exc()
        input("Press Enter to exit...")