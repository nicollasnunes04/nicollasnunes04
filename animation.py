
import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

# ==========================================
# CONFIGURAÇÕES DA ANIMAÇÃO
# ==========================================

INPUT_IMAGE = "assets/jurassicworld_background.jpg"
OUTPUT_GIF = "assets/jurassic-banner.gif"

FPS = 10
DURATION = 8
FRAMES = FPS * DURATION

MAX_WIDTH = 1200

ZOOM_AMOUNT = 0.07
PARTICLE_COUNT = 65

random.seed(42)

# ==========================================
# CARREGAR E PREPARAR A IMAGEM
# ==========================================

print("Carregando imagem original...")

image = Image.open(INPUT_IMAGE).convert("RGB")

original_width, original_height = image.size

if original_width > MAX_WIDTH:
    new_height = int(original_height * MAX_WIDTH / original_width)
    image = image.resize(
        (MAX_WIDTH, new_height),
        Image.Resampling.LANCZOS
    )

WIDTH, HEIGHT = image.size

print(f"Resolução: {WIDTH}x{HEIGHT}")

# ==========================================
# CRIAR PARTÍCULAS
# ==========================================

particles = []

for _ in range(PARTICLE_COUNT):
    particles.append({
        "x": random.uniform(0, WIDTH),
        "y": random.uniform(0, HEIGHT),
        "size": random.uniform(1, 3),
        "speed": random.randint(1, 3),
        "cycles": random.randint(1, 3),
        "phase": random.uniform(0, math.pi * 2),
        "brightness": random.randint(130, 255)
    })

# ==========================================
# GERAR QUADROS
# ==========================================

gif_frames = []

print("Gerando animação...")

for frame_number in range(FRAMES):

    progress = frame_number / FRAMES
    angle = progress * 2 * math.pi

    # Zoom suave: aproxima e depois afasta
    zoom = 1 + ZOOM_AMOUNT * (
        (1 - math.cos(angle)) / 2
    )

    scaled_width = int(WIDTH * zoom)
    scaled_height = int(HEIGHT * zoom)

    zoomed = image.resize(
        (scaled_width, scaled_height),
        Image.Resampling.LANCZOS
    )

    # Recortar mantendo o centro da imagem
    left = (scaled_width - WIDTH) // 2
    top = (scaled_height - HEIGHT) // 2

    frame = zoomed.crop((
        left,
        top,
        left + WIDTH,
        top + HEIGHT
    )).convert("RGBA")

    # ======================================
    # CAMADA DE PARTÍCULAS
    # ======================================

    glow_layer = Image.new(
        "RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0)
    )

    particle_layer = Image.new(
        "RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0)
    )

    glow_draw = ImageDraw.Draw(glow_layer)
    particle_draw = ImageDraw.Draw(particle_layer)

    for particle in particles:

        # Movimento vertical cíclico
        x = particle["x"]
        y = (
            particle["y"]
            - HEIGHT * particle["cycles"] * progress
        ) % HEIGHT

        # Movimento horizontal suave e periódico
        x += 12 * math.sin(
            angle + particle["phase"]
        )

        size = particle["size"]

        # Brilho pulsante
        pulse = (
            math.sin(angle + particle["phase"]) + 1
        ) / 2

        brightness = int(
            particle["brightness"] * (0.5 + pulse * 0.5)
        )

        alpha = int(100 + pulse * 120)

        # Partículas claras com leve tonalidade azul
        color = (170, 215, 255)

        # Halo luminoso
        glow_radius = size * 3

        glow_draw.ellipse(
            (
                x - glow_radius,
                y - glow_radius,
                x + glow_radius,
                y + glow_radius
            ),
            fill=(color[0], color[1], color[2], 65)
        )

        # Núcleo da partícula
        particle_draw.ellipse(
            (
                x - size,
                y - size,
                x + size,
                y + size
            ),
            fill=(
                min(255, brightness),
                min(255, brightness),
                255,
                alpha
            )
        )

    # Suavizar os halos
    glow_layer = glow_layer.filter(
        ImageFilter.GaussianBlur(radius=5)
    )

    # Combinar as camadas
    frame = Image.alpha_composite(frame, glow_layer)
    frame = Image.alpha_composite(frame, particle_layer)

    # Converter para paleta GIF
    frame = frame.convert("RGB").quantize(
        colors=256,
        method=Image.Quantize.MEDIANCUT
    )

    gif_frames.append(frame)

    if frame_number % 10 == 0:
        print(f"Quadro {frame_number + 1}/{FRAMES}")

# ==========================================
# EXPORTAR GIF
# ==========================================

print("Exportando GIF...")

gif_frames[0].save(
    OUTPUT_GIF,
    save_all=True,
    append_images=gif_frames[1:],
    duration=1000 // FPS,
    loop=0,
    optimize=True,
    disposal=2
)

print("\nAnimação concluída!")
print(f"Arquivo salvo em: {OUTPUT_GIF}")
