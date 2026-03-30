import os
from PIL import Image, ImageDraw, ImageFont
import requests
from io import BytesIO

# --- CONFIGURACIÓN ---
OUTPUT_DIR = "pines_generados"
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

# Datos del producto (Simulado, luego lo haremos dinámico con un scraper)
producto = {
    "nombre": "Teclado Mecánico Minimalista",
    "precio": "$899 MXN",
    "url_imagen": "https://m.media-amazon.com/images/I/61NlPjR-O+L._AC_SL1500_.jpg", # Imagen de ejemplo de un teclado
}

def crear_pin(data, filename):
    print(f"🎨 Generando Pin para: {data['nombre']}...")
    
    # Simular ser un navegador real para que no nos bloqueen
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    
    # 1. Crear lienzo vertical (1000x1500px)
    canvas = Image.new('RGB', (1000, 1500), color=(255, 255, 255))
    draw = ImageDraw.Draw(canvas)
    
    # 2. Descargar imagen del producto con 'headers'
    try:
        response = requests.get(data['url_imagen'], headers=headers, timeout=10)
        prod_img = Image.open(BytesIO(response.content))
    except Exception as e:
        print(f"❌ Error al bajar la imagen: {e}. Usando marcador de posición...")
        prod_img = Image.new('RGB', (800, 800), color=(200, 200, 200)) # Imagen gris si falla
    
    # Redimensionar imagen del producto para que quepa bien
    prod_img.thumbnail((900, 900))
    canvas.paste(prod_img, (50, 200)) # Pegar en el centro
    
    # 3. Añadir Texto (Título y Precio)
    # Nota: Si no encuentra fuente específica, usará la básica.
    try:
        font_titulo = ImageFont.truetype("arial.ttf", 60)
        font_precio = ImageFont.truetype("arial.ttf", 80)
    except:
        font_titulo = ImageFont.load_default()
        font_precio = ImageFont.load_default()

    # Escribir Título
    draw.text((500, 1200), data['nombre'], fill=(0, 0, 0), font=font_titulo, anchor="mm")
    
    # Escribir Precio (Llamativo en color verde Amazon)
    draw.text((500, 1350), f"OFERTA: {data['precio']}", fill=(20, 120, 20), font=font_precio, anchor="mm")
    
    # 4. Guardar el Pin final
    save_path = os.path.join(OUTPUT_DIR, filename)
    canvas.save(save_path)
    print(f"✅ Pin guardado en: {save_path}")

if __name__ == "__main__":
    crear_pin(producto, "pin_teclado.jpg")
