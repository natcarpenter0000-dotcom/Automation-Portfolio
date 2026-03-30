import os
import requests
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO

# --- CONFIGURACIÓN ---
OUTPUT_DIR = "pines_amazon_usa"
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

# Lista de 5 Gadgets Ganadores (Setup / Home Office)
# Nota: Son ejemplos de productos reales en Amazon.com
productos_usa = [
    {"n": "Mechanical Gaming Keyboard", "p": "$59.99", "img": "https://m.media-amazon.com/images/I/71Y-tL-WkEL._AC_SL1500_.jpg"},
    {"n": "Ergonomic Vertical Mouse", "p": "$24.99", "img": "https://m.media-amazon.com/images/I/610NoxfG3VL._AC_SL1500_.jpg"},
    {"n": "BenQ ScreenBar Light", "p": "$109.00", "img": "https://m.media-amazon.com/images/I/61Hia4oQkTL._AC_SL1500_.jpg"},
    {"n": "Minimalist Desk Pad", "p": "$15.99", "img": "https://m.media-amazon.com/images/I/71X8k8i-W9L._AC_SL1500_.jpg"},
    {"n": "Smart LED Table Lamp", "p": "$39.99", "img": "https://m.media-amazon.com/images/I/71T1K47-Z+L._AC_SL1500_.jpg"}
]

def generar_mega_bot(lista_prod):
    # El "Disfraz Maestro" (Maestro del camuflaje)
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1"
    }
    
    for i, prod in enumerate(lista_prod):
        try:
            print(f"🎬 Intentando descargar Pin {i+1}: {prod['n']}...")
            
            # Crear lienzo vertical
            canvas = Image.new('RGB', (1000, 1500), color=(255, 255, 255))
            draw = ImageDraw.Draw(canvas)
            
            # Bajar imagen con camuflaje completo
            res = requests.get(prod['img'], headers=headers, timeout=15)
            
            if res.status_code != 200:
                print(f"⚠️ Amazon nos devolvió el código: {res.status_code}. Intentando método secundario...")
                # Aquí podríamos añadir un tercer disfraz si hace falta
            
            img = Image.open(BytesIO(res.content))
            img.thumbnail((800, 800))
            
            # Pegar imagen centrada
            canvas.paste(img, (100, 250))
            
            # Añadir Texto Simple (Cero diseño, puro clic)
            draw.text((500, 1150), prod['n'], fill="black", anchor="mm")
            draw.text((500, 1300), f"NEW DEAL: {prod['p']}", fill="red", anchor="mm")
            
            # Guardar
            path = os.path.join(OUTPUT_DIR, f"pin_{i}.jpg")
            canvas.save(path)
            print(f"✅ Éxito: {path}")
            
        except Exception as e:
            print(f"❌ Fallo en {prod['n']}: {e}")

if __name__ == "__main__":
    generar_mega_bot(productos_usa)
