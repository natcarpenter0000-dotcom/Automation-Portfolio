import google.generativeai as genai
import requests
import asyncio
import os
import time

# --- CONFIGURACIÓN DE APIS (LLAVES) ---
# Usamos tu ElevenLabs Key proporcionada y buscamos una de Gemini disponible
ELEVENLABS_API_KEY = "sk_28d9dfffd419a61a1365f9fd0656fd74adf56a54cde072c4"
GEMINI_API_KEY = "AIzaSyBLs2cieU8qTfzAEopjzNMKZVhlbriMczU" # Se intentará obtener del entorno si no se pone aquí

# --- CONFIGURACIÓN DE ARCHIVOS ---
VIDEO_ENTRADA = "wolf_tutorial.mp4" 
VIDEO_SALIDA = "WOLF_TUTORIAL_FINAL.mp4"
# ID de Voz de ElevenLabs (Antoni es una voz masculina muy profunda y profesional para el estilo WOLF)
VOICE_ID = "onwK4e9ZLuTAKqWW03af" # Antoni

def generate_elevenlabs_audio(text, output_path):
    print(f"🎙️ Generando narración dinámica con ElevenLabs...")
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}"
    
    headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": ELEVENLABS_API_KEY
    }
    
    data = {
        "text": text,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": 0.4,
            "similarity_boost": 0.8,
            "style": 0.5,
            "use_speaker_boost": True
        }
    }

    try:
        response = requests.post(url, json=data, headers=headers)
        if response.status_code == 200:
            with open(output_path, 'wb') as f:
                f.write(response.content)
            return True
        else:
            print(f"❌ Error ElevenLabs: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Fallo de conexión con ElevenLabs: {e}")
        return False

async def ejecutar_todo_automatico():
    # Obtener API Key de Gemini desde el entorno si es posible
    api_key = GEMINI_API_KEY
    if api_key == "TU_GEMINI_API_KEY_AQUI":
         api_key = os.environ.get("GEMINI_API_KEY", "")
    
    if not api_key:
        print("⚠️ ERROR: Falta tu GEMINI_API_KEY. Ve a https://aistudio.google.com/ y consíguela gratis.")
        return

    if not os.path.exists(VIDEO_ENTRADA):
        print(f"❌ Error: El archivo '{VIDEO_ENTRADA}' no existe en esta carpeta.")
        return

    print(f"🚀 [PASO 1] Subiendo video a la IA para análisis visual...")
    genai.configure(api_key=api_key)
    video_upload = genai.upload_file(path=VIDEO_ENTRADA)
    
    # Esperar procesamiento
    while video_upload.state.name == "PROCESSING":
        print("⏳ Analizando escenas...", end="\r")
        time.sleep(2)
        video_upload = genai.get_file(video_upload.name)

    print("\n🚀 [PASO 2] Gemini está redactando tu guion maestro...")
    model = genai.GenerativeModel("gemini-1.5-pro")
    
    prompt = """
    Eres el locutor oficial de 'Wolf Vision Pro'. Analiza este tutorial.
    Escribe una narración épica y tecnológica para este video. 
    Explica lo que el usuario ve en pantalla (instalación, interfaz, reproducción).
    Sé directo, dinámico y con mucha autoridad.
    Responde SOLAMENTE con el texto de la narración en español.
    """

    try:
        response = model.generate_content([video_upload, prompt])
        guion = response.text.strip()
    except Exception as e:
        print(f"❌ Error al consultar a Gemini: {e}")
        return
    
    print("-" * 30)
    print("GUION GENERADO:")
    print(guion)
    print("-" * 30)

    # [PASO 3] Generar Voz
    audio_temp = "temp_voice.mp3"
    print("🚀 [PASO 3] Creando voz con ElevenLabs...")
    if generate_elevenlabs_audio(guion, audio_temp):
        
        # [PASO 4] Fusión Final
        print("🚀 [PASO 4] Uniendo todo con FFmpeg...")
        comando = f'ffmpeg -i "{VIDEO_ENTRADA}" -i "{audio_temp}" -c:v copy -map 0:v:0 -map 1:a:0 -y -shortest "{VIDEO_SALIDA}"'
        
        resultado = os.system(comando)
        if resultado == 0:
            print(f"\n✨ ¡MAGIA COMPLETADA! ✨")
            print(f"Tu video narrado está listo aquí: {VIDEO_SALIDA}")
            if os.path.exists(audio_temp): os.remove(audio_temp)
        else:
            print("\n❌ Error al usar FFmpeg. Asegúrate de tenerlo instalado.")
    
    # Limpiar nube
    try:
        genai.delete_file(video_upload.name)
    except: pass

if __name__ == "__main__":
    asyncio.run(ejecutar_todo_automatico())
