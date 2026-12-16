"""Load Math Adventure artwork with visible, drawn fallbacks."""
import logging
from pathlib import Path

import pygame

ASSET_DIR = Path(__file__).resolve().parent / "assets"
WORLD_ART = ("dino-valley", "pirate-cove", "safari-sunrise", "dragon-castle")
LOG = logging.getLogger(__name__)


def cover(image, size):
    """Scale to cover the destination without stretching the image."""
    width, height = image.get_size()
    scale = max(size[0] / width, size[1] / height)
    scaled = pygame.transform.smoothscale(image, (round(width * scale), round(height * scale)))
    crop = pygame.Rect(0, 0, *size)
    crop.center = scaled.get_rect().center
    return scaled.subsurface(crop).copy()


def background(world, size):
    path = ASSET_DIR / "backgrounds" / f"{WORLD_ART[world]}.jpg"
    try:
        return cover(pygame.image.load(str(path)).convert(), size)
    except (OSError, pygame.error) as exc:
        LOG.warning("Could not load background %s: %s; using drawn fallback", path, exc)
        return _draw_background(world, size)


def character(world, size):
    path = ASSET_DIR / "characters" / f"{WORLD_ART[world]}.png"
    try:
        image = pygame.image.load(str(path)).convert_alpha()
        scale = min(size[0] / image.get_width(), size[1] / image.get_height())
        dimensions = (max(1, round(image.get_width() * scale)),
                      max(1, round(image.get_height() * scale)))
        return pygame.transform.smoothscale(image, dimensions)
    except (OSError, pygame.error) as exc:
        LOG.warning("Could not load character %s: %s; using drawn fallback", path, exc)
        return None


def font(size):
    path = ASSET_DIR / "fonts" / "Fredoka-SemiBold.ttf"
    try:
        return pygame.font.Font(str(path), size)
    except (OSError, pygame.error) as exc:
        LOG.warning("Could not load font %s: %s; using system font", path, exc)
        return pygame.font.SysFont("arial", size, bold=True)


def world_card(image, size):
    image = cover(image, size).convert_alpha()
    mask = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=15)
    image.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    shade = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.rect(shade, (12, 31, 57, 150), shade.get_rect(), border_radius=15)
    image.blit(shade, (0, 0))
    return image


def _draw_background(world, size):
    width, height = size
    screen = pygame.Surface(size)
    sky = ((145, 210, 252), (116, 204, 247), (255, 213, 147), (164, 211, 250))[world]
    screen.fill(sky)
    for x, y in ((110, 125), (420, 105), (835, 120), (1010, 155)):
        pygame.draw.ellipse(screen, (246, 252, 255), (x, y, 100, 34))
        pygame.draw.circle(screen, (246, 252, 255), (x + 30, y), 22)
        pygame.draw.circle(screen, (246, 252, 255), (x + 65, y + 2), 25)
    if world == 1:
        pygame.draw.rect(screen, (47, 166, 207), (0, 285, width, height - 285))
        for y in range(310, 580, 35):
            pygame.draw.line(screen, (119, 220, 226), (0, y), (width, y), 3)
        pygame.draw.ellipse(screen, (246, 215, 153), (-70, 530, width + 140, 320))
        pygame.draw.polygon(screen, (119, 176, 127), [(850, 360), (970, 260), (1100, 300), (1100, 400)])
        pygame.draw.rect(screen, (247, 247, 238), (1000, 190, 37, 115), border_radius=5)
        pygame.draw.polygon(screen, (193, 81, 69), [(994, 190), (1019, 170), (1043, 190)])
        pygame.draw.rect(screen, (108, 153, 171), (1011, 215, 13, 19))
    elif world == 0:
        pygame.draw.ellipse(screen, (123, 194, 129), (-200, 320, 850, 430))
        pygame.draw.ellipse(screen, (87, 172, 115), (420, 300, 900, 460))
        pygame.draw.rect(screen, (225, 238, 170), (0, 575, width, 145))
        for x in (100, 950):
            pygame.draw.rect(screen, (148, 105, 76), (x, 400, 30, 190), border_radius=12)
            pygame.draw.circle(screen, (73, 158, 94), (x + 15, 390), 85)
    elif world == 2:
        pygame.draw.ellipse(screen, (232, 175, 101), (-160, 300, 850, 430))
        pygame.draw.ellipse(screen, (246, 195, 115), (330, 350, 1000, 400))
        pygame.draw.rect(screen, (249, 218, 154), (0, 580, width, 140))
        for x in (100, 975):
            pygame.draw.rect(screen, (74, 141, 91), (x, 435, 28, 140), border_radius=14)
            pygame.draw.rect(screen, (74, 141, 91), (x - 24, 460, 28, 55), border_radius=14)
    else:
        pygame.draw.polygon(screen, (112, 160, 185), [(0, 560), (220, 255), (450, 560)])
        pygame.draw.polygon(screen, (126, 177, 200), [(440, 560), (780, 205), (1100, 560)])
        pygame.draw.polygon(screen, (247, 251, 255), [(688, 300), (780, 205), (863, 300), (815, 278), (780, 295), (745, 275)])
        pygame.draw.rect(screen, (210, 233, 239), (0, 575, width, 145))
    return screen


def companion(screen, image):
    if image is not None:
        screen.blit(image, image.get_rect(midbottom=(120, 616)))
        return
    # Keep the game playable even when an artwork file is missing.
    orange, dark, light = (229, 91, 48), (156, 58, 38), (255, 171, 105)
    for side in (-1, 1):
        for y in (470, 492, 514):
            pygame.draw.line(screen, dark, (115 + side * 48, y), (115 + side * 90, y + 30), 10)
        pygame.draw.line(screen, orange, (115 + side * 52, 443), (115 + side * 86, 405), 16)
        pygame.draw.ellipse(screen, orange, (115 + side * 90 - 25, 370, 50, 64))
        pygame.draw.ellipse(screen, light, (115 + side * 90 - 16, 377, 19, 30))
    pygame.draw.ellipse(screen, dark, (42, 419, 146, 115))
    pygame.draw.ellipse(screen, orange, (45, 412, 140, 110))
    pygame.draw.ellipse(screen, light, (72, 470, 87, 44))
    for x in (82, 146):
        pygame.draw.circle(screen, dark, (x, 414), 20)
        pygame.draw.circle(screen, (255, 255, 255), (x, 410), 17)
        pygame.draw.circle(screen, (24, 44, 60), (x, 411), 9)
        pygame.draw.circle(screen, (255, 255, 255), (x - 3, 407), 3)
    pygame.draw.arc(screen, dark, (85, 443, 60, 42), 3.3, 6.1, 5)
