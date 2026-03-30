import os
from PIL import Image, ImageDraw, ImageFont
import textwrap

def automatizar_bestsellers_3D():
    ruta_salida = "C:\\Users\\natwolf\\.gemini\\antigravity\\scratch\\generador_ingresos\\archivos_listos"
    if not os.path.exists(ruta_salida):
        os.makedirs(ruta_salida)
        
    frases_virales = [
        "I paused my game to be here.", 
        "I write code so my cat can have a better life.",
        "I am not arguing, I am just explaining why I am right.",
        "I'm not anti-social. I'm selectively social.",
        "Trust me, I'm an Engineer.",
        "I don't age, I level up.",
        "My train of thought derailed.",
        "Cute enough to stop your heart, skilled enough to restart it.",
        "Depresso: The feeling you get when you run out of coffee.",
        "A Programmer doesn't sleep, he just waits.",
        "Sarcasm Loading... Please Wait"
    ]
    
    try:
        # Fuente gigante
        fuente = ImageFont.truetype("C:\\Windows\\Fonts\\impact.ttf", 400)
    except IOError:
        fuente = ImageFont.load_default()

    print(f"Generando {len(frases_virales)} diseños 3D Premium (En inglés)...")
    
    for i, frase in enumerate(frases_virales):
        ancho, alto = 4500, 5400
        imagen = Image.new('RGBA', (ancho, alto), (255, 255, 255, 0))
        d = ImageDraw.Draw(imagen)
        
        lineas = textwrap.wrap(frase, width=15)
        
        # Calcular altura para centrar perfectamente en la playera
        lineas_con_bbox = []
        altura_total = 0
        for l in lineas:
            bbox = d.textbbox((0, 0), l, font=fuente)
            alto_linea = bbox[3] - bbox[1]
            lineas_con_bbox.append((l, bbox[2]-bbox[0], alto_linea))
            altura_total += alto_linea + 50
        altura_total -= 50
        
        y_texto = (alto - altura_total) / 2
        
        # COLORES DE SUPERVENTAS: Estilo "Retro Vaporwave / Cyberpunk"
        # La sombra será Rosa Neón Brillante, y el texto será Azul Cian Brillante
        sombra_color = (255, 20, 147, 255) # Deep Pink (Neón)
        texto_principal_color = (0, 255, 255, 255) # Cyan (Neón)
        
        # Distancia de la sombra en 3D
        offset = 35 

        for l, ancho_linea, alto_linea in lineas_con_bbox:
            x_texto = (ancho - ancho_linea) / 2
            
            # Dibujar la SOMBRA 3D detrás
            d.text((x_texto + offset, y_texto + offset), l, font=fuente, fill=sombra_color)
            
            # Dibujar el texto PRINCIPAL (Azul relámpago)
            d.text((x_texto, y_texto), l, font=fuente, fill=texto_principal_color)
            
            # Para hacer las letras aún más legibles, le pondré un microborde blanco
            d.text((x_texto, y_texto), l, font=fuente, fill=texto_principal_color, stroke_width=4, stroke_fill=(255,255,255,255))
            
            y_texto += alto_linea + 50
            
        nombre = f"3D_Premium_ENG_{i+1}.png"
        imagen.save(os.path.join(ruta_salida, nombre))
        print(f"✅ Diseño Premium Guardado: {nombre}")
        
    print("¡Terminado!")

if __name__ == '__main__':
    automatizar_bestsellers_3D()
