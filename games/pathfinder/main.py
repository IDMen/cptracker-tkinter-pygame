import pygame
import sys
import os

current_dir = os.path.dirname(__file__)
sys.path.append(current_dir)

from game import Game


def main():
    pygame.init()
    pygame.display.set_caption("PATHFINDER ARENA")

    screen = pygame.display.set_mode((1280, 780), pygame.RESIZABLE)
    clock = pygame.time.Clock()

    game = Game(screen)

    running = True

    while running:
        dt = clock.tick(60) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                game.handle_event(event)

        game.update(dt)
        game.draw()
        pygame.display.flip()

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