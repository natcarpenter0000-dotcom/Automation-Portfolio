import os
from PIL import Image, ImageDraw, ImageFont

def generar_textos_masivos():
    # Carpeta de salida (crearla si no existe)
    ruta_salida = r"C:\Users\natwolf\.gemini\antigravity\scratch\generador_ingresos\archivos_listos\textos_virales"
    if not os.path.exists(ruta_salida):
        os.makedirs(ruta_salida)
        
    # Lienzo Transparente Gigante para Redbubble (Estándar Playeras)
    ancho_lienzo, alto_lienzo = 4500, 5400
    
    # Intentamos cargar una fuente gruesa y profesional muy vendida (Arial Black o Impact)
    try:
        # Arial Black es excelente para el minimalismo moderno en ropa
        fuente_principal = ImageFont.truetype("C:\\Windows\\Fonts\\ariblk.ttf", 450)
    except IOError:
        try:
            # Plan B: Impact (Un clásico de impacto)
            fuente_principal = ImageFont.truetype("C:\\Windows\\Fonts\\impact.ttf", 500)
        except IOError:
            print("No se encontraron tipografías avanzadas. Usando la por defecto...")
            fuente_principal = ImageFont.load_default()

    # Nuestro "Pack Oro" de 10 Frases Virales formatedas estéticamente con saltos de línea (\n)
    frases_virales = [
        {
            "texto": "I'm not arguing;\nI'm just explaining\nwhy I'm right.", 
            "color_texto": (255, 255, 255, 255), # Blanco puro
            "color_borde": None,
            "nombre_archivo": "1_Not_Arguing.png"
        },
        {
            "texto": "SARCASM\nJust one of the many\nservices I offer.", 
            "color_texto": (255, 215, 0, 255), # Amarillo Oro
            "color_borde": (0, 0, 0, 255),
            "nombre_archivo": "2_Sarcasm_Service.png"
        },
        {
            "texto": "In my defense,\nI was left\nunsupervised.", 
            "color_texto": (255, 255, 255, 255),
            "color_borde": None,
            "nombre_archivo": "3_Unsupervised.png"
        },
        {
            "texto": "Sorry I'm late.\nI didn't want\nto come.", 
            "color_texto": (255, 100, 100, 255), # Rojo Suave/Pastel
            "color_borde": None,
            "nombre_archivo": "4_Sorry_Late.png"
        },
        {
            "texto": "My brain has\ntoo many\ntabs open.", 
            "color_texto": (0, 255, 200, 255), # Cyber Verde/Azul
            "color_borde": (0, 100, 50, 255),
            "nombre_archivo": "5_Too_Many_Tabs.png"
        },
        {
            "texto": "I'm not lazy;\nI'm on\nenergy-saving mode.", 
            "color_texto": (255, 255, 255, 255),
            "color_borde": None,
            "nombre_archivo": "6_Energy_Saving.png"
        },
        {
            "texto": "Proceed with caution.\nBrain loading...", 
            "color_texto": (255, 150, 0, 255), # Naranja Alerta
            "color_borde": None,
            "nombre_archivo": "7_Brain_Loading.png"
        },
        {
            "texto": "It's fine.\nI'm fine.\nEverything is fine.", 
            "color_texto": (200, 200, 200, 255), # Tonos grises cansados
            "color_borde": None,
            "nombre_archivo": "8_Everything_Is_Fine.png"
        },
        {
            "texto": "I CAN'T\nADULT TODAY.", 
            "color_texto": (255, 255, 255, 255),
            "color_borde": (100, 100, 100, 255),
            "nombre_archivo": "9_Cant_Adult.png"
        },
        {
            "texto": "Chaos\nCoordinator.", 
            "color_texto": (255, 105, 180, 255), # Rosa Fuerte (Muy vendido para mamás/maestras)
            "color_borde": None,
            "nombre_archivo": "10_Chaos_Coordinator.png"
        }
    ]

    print("🚀 Iniciando Máquina Generadora de Bestsellers Textuales (Ráfaga)...")
    
    for item in frases_virales:
        # 1. Crear lienzo nuevo 100% transparente para cada diseño
        lienzo = Image.new('RGBA', (ancho_lienzo, alto_lienzo), (255, 255, 255, 0))
        d = ImageDraw.Draw(lienzo)
        
        texto = item["texto"]
        # Calcular proporciones de la caja de texto
        # multiline_textbbox te da las coordenadas (left, top, right, bottom) del texto
        caja_texto = d.multiline_textbbox((0, 0), texto, font=fuente_principal, align="center")
        ancho_texto = caja_texto[2] - caja_texto[0]
        alto_texto = caja_texto[3] - caja_texto[1]
        
        # 2. Centramos matemáticamente en el medio de la playera
        x_centro = (ancho_lienzo - ancho_texto) / 2
        # Lo subimos un poco del centro exacto, porque en playeras se ve mejor en el pecho alto.
        y_centro = (alto_lienzo - alto_texto) / 2 - 500 
        
        # 3. Dibujar el texto!
        if item["color_borde"]:
            # Con borde grueso para hacerlo estilo "Sticker/Impacto"
            d.multiline_text(
                (x_centro, y_centro), 
                texto, 
                font=fuente_principal, 
                fill=item["color_texto"], 
                align="center",
                stroke_width=18,
                stroke_fill=item["color_borde"]
            )
        else:
            # Estilo limpio y minimalista
            d.multiline_text(
                (x_centro, y_centro), 
                texto, 
                font=fuente_principal, 
                fill=item["color_texto"], 
                align="center"
            )
            
        # 4. Exportar el archivo
        ruta_final = os.path.join(ruta_salida, item["nombre_archivo"])
        lienzo.save(ruta_final)
        print(f"✅ ¡Diseño creado y optimizado!: {item['nombre_archivo']}")

    print("\n🎉 ¡RÁFAGA COMPLETADA! Tienes 10 diseños de texto ganadores listos para subir.")
    print(f"📂 Los puedes encontrar en: {ruta_salida}")

if __name__ == '__main__':
    generar_textos_masivos()
