from PIL import Image, ImageDraw, ImageFont
import math

def create_clipforge_logo(size=256):
    """Genera el logo de ClipForge"""
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Fondo circular con gradiente simulado
    center = size // 2
    radius = size // 2 - 10
    
    # Círculo exterior - color principal #1A1A2E
    for i in range(radius, 0, -1):
        ratio = i / radius
        r = int(26 + (60 - 26) * (1 - ratio))
        g = int(26 + (20 - 26) * (1 - ratio))
        b = int(46 + (80 - 46) * (1 - ratio))
        draw.ellipse(
            [center - i, center - i, center + i, center + i],
            fill=(r, g, b, 255)
        )
    
    # Icono: Tijeras estilizadas (símbolo de edición)
    # Triángulo play - naranja #FF6B35
    play_color = (255, 107, 53, 255)
    accent_color = (0, 212, 255, 255)  # Azul cyan
    
    # Hexágono decorativo
    hex_points = []
    for i in range(6):
        angle = math.pi / 3 * i - math.pi / 6
        hx = center + int(radius * 0.7 * math.cos(angle))
        hy = center + int(radius * 0.7 * math.sin(angle))
        hex_points.append((hx, hy))
    
    draw.polygon(hex_points, outline=accent_color, fill=None)
    draw.line(hex_points + [hex_points[0]], fill=accent_color, width=3)
    
    # Símbolo de play grande
    play_size = size // 3
    px = center - play_size // 3
    py = center - play_size // 2
    play_triangle = [
        (px, py),
        (px, py + play_size),
        (px + play_size, center)
    ]
    draw.polygon(play_triangle, fill=play_color)
    
    # Línea de timeline
    line_y = center + size // 4
    draw.rectangle([size//6, line_y - 4, size*5//6, line_y + 4], 
                   fill=accent_color)
    
    # Marcadores del timeline
    for x in [size//4, size//2, size*3//4]:
        draw.ellipse([x-6, line_y-6, x+6, line_y+6], fill=play_color)
    
    # Borde exterior brillante
    draw.ellipse([8, 8, size-8, size-8], outline=(0, 212, 255, 180), width=3)
    
    img.save('assets/logo.png')
    
    # Versión pequeña para taskbar
    img_small = img.resize((48, 48), Image.LANCZOS)
    img_small.save('assets/logo_48.png')
    
    print("Logo generado exitosamente!")
    return img

if __name__ == "__main__":
    create_clipforge_logo()