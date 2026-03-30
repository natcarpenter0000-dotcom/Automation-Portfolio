import os
import io
from PIL import Image, ImageDraw, ImageFont
import textwrap

# Importamos la Inteligencia Artificial para quitar fondos
try:
    from rembg import remove
except ImportError:
    print("Error: Necesitas instalar rembg primero. Ejecuta en tu consola: pip install rembg")
    exit()

def procesar_imagen_ia_con_texto(ruta_imagen_ia, frase_ingles, nombre_salida):
    print(f"[{nombre_salida}] 1. Cargando imagen original: {ruta_imagen_ia}")
    
    # 1. Quitar el Fondo usando IA (rembg)
    try:
        with open(ruta_imagen_ia, 'rb') as i:
            input_data = i.read()
        
        print(f"[{nombre_salida}] 2. IA trabajando: Eliminando el fondo cuadrado... (Puede tardar de 5 a 10 segundos)")
        output_data = remove(input_data)
        
        imagen_sin_fondo = Image.open(io.BytesIO(output_data)).convert("RGBA")
    except Exception as e:
        print(f"Error al intentar quitar el fondo. Asegúrate de que la ruta de la imagen sea correcta: {e}")
        return

    # 2. Lienzo 4500x5400 y ampliación
    print(f"[{nombre_salida}] 3. Redimensionando gigante a formato Redbubble...")
    ancho_lienzo, alto_lienzo = 4500, 5400
    lienzo = Image.new('RGBA', (ancho_lienzo, alto_lienzo), (255, 255, 255, 0))
    d = ImageDraw.Draw(lienzo)
    
    # Ajustamos la imagen a unos 3800px de ancho sin que pierda demasiada de su forma
    max_ancho_foto = 3800
    proporcion = max_ancho_foto / float(imagen_sin_fondo.size[0])
    nuevo_alto = int(float(imagen_sin_fondo.size[1]) * float(proporcion))
    imagen_sin_fondo = imagen_sin_fondo.resize((max_ancho_foto, nuevo_alto), Image.Resampling.LANCZOS)
    
    # Pegar la foto sin fondo más hacia abajo para que la frase quepa arriba en el pecho
    x_foto = int((ancho_lienzo - max_ancho_foto) / 2)
    y_foto = int((alto_lienzo - nuevo_alto) / 2) + 300
    
    # Esta línea pega la imagen pero respeta la transparencia (.png)
    lienzo.paste(imagen_sin_fondo, (x_foto, y_foto), imagen_sin_fondo)

    # 3. Tipografía de Título Épico
    try:
        fuente = ImageFont.truetype("C:\\Windows\\Fonts\\impact.ttf", 350) 
    except IOError:
        fuente = ImageFont.load_default()

    lineas = textwrap.wrap(frase_ingles, width=20) 
    y_texto = 300 
    
    sombra_color = (255, 20, 147, 255) # Rosa Neón Retro
    offset = 25 

    print(f"[{nombre_salida}] 4. Pintando la frase en 3D...")
    for linea in lineas:
        bbox = d.textbbox((0, 0), linea, font=fuente)
        ancho_l = bbox[2] - bbox[0]
        alto_l = bbox[3] - bbox[1]
        x_texto = (ancho_lienzo - ancho_l) / 2
        
        # Sombra Rosa 3D profunda
        d.text((x_texto + offset, y_texto + offset), linea, font=fuente, fill=sombra_color)
        
        # Texto Blanco Brillante Principal con un borde NEGRO súper grueso
        # (El borde negro permite que se lea aunque el fondo sea claro)
        d.text((x_texto, y_texto), linea, font=fuente, fill=(255,255,255,255), stroke_width=15, stroke_fill=(0,0,0,255))
        
        y_texto += alto_l + 20

    # 4. Guardar
    ruta_salida = "C:\\Users\\natwolf\\.gemini\\antigravity\\scratch\\generador_ingresos\\archivos_listos"
    if not os.path.exists(ruta_salida):
        os.makedirs(ruta_salida)
        
    ruta_final = os.path.join(ruta_salida, nombre_salida)
    lienzo.save(ruta_final)
    print(f"✅ ¡Diseño Premium Master Finalizado! Se encuentra en: {ruta_final}")


# ==========================================
# ÁREA DE USO (TÚ CONFIGURAS ESTO)
# ==========================================
if __name__ == '__main__':
    # 1. Pon aquí el nombre de la foto de Inteligencia Artificial que guardaste en tu carpeta
    imagen_cruda_desde_IA = "mi_gato.png" 
    
    # 2. Escribe la frase millonaria en inglés que quieres acompañando a la foto
    frase_chistosa = "I HACKED THE MAINFRAME"
    
    # 3. Ponle un nombre al archivo final para subirlo a Redbubble
    nombre_archivo_final = "IA_Premium_Hacker.png"
    
    # ==========================================
    # CÓMO ACTIVARLO:
    # Cuando tengas tu imagen lista (ej. mi_gato.png) en la carpeta \generador_ingresos\,
    # BÓRRALE el "#" al inicio de la línea de abajo y dale 'Run' a este código en tu editor:
    
    # procesar_imagen_ia_con_texto(imagen_cruda_desde_IA, frase_chistosa, nombre_archivo_final)
    
    print("Script Generador Master Cargado. Sigue las instrucciones al final del archivo para usarlo.")
