import os
from PIL import Image, ImageDraw, ImageFont

def generar_estilo_glitch_tabs():
    ruta_salida_carpeta = r"C:\Users\natwolf\.gemini\antigravity\scratch\generador_ingresos\archivos_listos"
    
    # 1. Lienzo 4500x5400 Transparente
    ancho_lienzo, alto_lienzo = 4500, 5400
    lienzo = Image.new('RGBA', (ancho_lienzo, alto_lienzo), (255, 255, 255, 0))
    d = ImageDraw.Draw(lienzo)
    
    # 2. Usaremos la famosa tipografía "IMPACT" (La reina de los memes y el texto rudo cibernético)
    tamano_fuente = 650
    try:
        fuente = ImageFont.truetype("C:\\Windows\\Fonts\\impact.ttf", tamano_fuente)
    except IOError:
        print("Fuente Impact no encontrada, usando por defecto.")
        fuente = ImageFont.load_default()

    # 3. Frase
    texto = "MY BRAIN HAS\nTOO MANY\nTABS OPEN"

    # Colores ESTILO TIK-TOK / CYBERPUNK GLITCH (Aberración Cromática)
    color_cyan = (0, 255, 255, 255)       # Cyan puro
    color_magenta = (255, 0, 255, 255)    # Magenta puro
    color_blanco = (255, 255, 255, 255)   # Blanco puro
    
    # Cuántos pixeles se desfasará para crear el "fallo cerebral / informático"
    offset_glitch = 25             
    
    # Centrado matemático
    caja_texto = d.multiline_textbbox((0, 0), texto, font=fuente, align="center")
    ancho_texto = caja_texto[2] - caja_texto[0]
    alto_texto = caja_texto[3] - caja_texto[1]
    
    x = (ancho_lienzo - ancho_texto) / 2
    y = (alto_lienzo - alto_texto) / 2 - 300
    
    print("Aplicando efecto Cyberpunk GLITCH (Fallo de sistema) a la imagen...")
    
    # PASO A: Capa Magenta (A la derecha y un poco abajo)
    d.multiline_text(
        (x + offset_glitch, y + offset_glitch), 
        texto, 
        font=fuente, 
        fill=color_magenta, 
        align="center"
    )
    
    # PASO B: Capa Cyan (A la izquierda y un poco arriba)
    d.multiline_text(
        (x - offset_glitch, y - offset_glitch), 
        texto, 
        font=fuente, 
        fill=color_cyan, 
        align="center"
    )
    
    # PASO C: Capa Blanca Principal (Al Centro PERFECTO)
    # Le ponemos un levísimo contorno negro para que parta las luces de atrás
    d.multiline_text(
        (x, y), 
        texto, 
        font=fuente, 
        fill=color_blanco, 
        align="center",
        stroke_width=5,
        stroke_fill=(0, 0, 0, 255)
    )
    
    # Guardar la imagen
    ruta_final = os.path.join(ruta_salida_carpeta, "Too_Many_Tabs_Glitch.png")
    lienzo.save(ruta_final)
    print(f"✅ ¡Diseño Cyberpunk Glitch creado exitosamente!: {ruta_final}")

if __name__ == '__main__':
    generar_estilo_glitch_tabs()
