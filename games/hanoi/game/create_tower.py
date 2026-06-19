import pygame

pygame.init()

width, height = 80, 300
surface = pygame.Surface((width, height), pygame.SRCALPHA)

center_x = width // 2

for y in range(height):
    t = y / height
    r = int(255 * abs((t - 0.5) * 2))
    g = int(255 * (1 - abs((t - 0.5) * 2)))
    b = int(255 * (1 - t))

    color = (r, g, b)

    for i in range(8, 0, -1):
        alpha = int(15 * i)   
        pygame.draw.line(
            surface,
            (*color, alpha),
            (center_x - i, y),
            (center_x + i, y)
        )

    pygame.draw.line(
        surface,
        (255, 255, 255, 255),
        (center_x, y),
        (center_x, y)
    )

pygame.image.save(surface, "assets/images/tower.png")
print("🔥 NICE tower created!")