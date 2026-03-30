import google.generativeai as genai
import edge_tts
import asyncio
import os
import json
import time

# --- CONFIGURACIÓN ---
# Asegúrate de tener tu API KEY en una variable de entorno o pégala aquí
# Recomendado: setx GEMINI_API_KEY "tu_llave"
API_KEY = os.environ.get("GEMINI_API_KEY", "TU_API_KEY_AQUI")
VIDEO_FILE = "wolf_tutorial.mp4"
AUDIO_OUTPUT_DIR = "public"
VOICE = "es-MX-JorgeNeural" # Voz masculina profesional

genai.configure(api_key=API_KEY)

async def analyze_video_and_generate_audio():
    if not os.path.exists(VIDEO_FILE):
        print(f"❌ Error: No se encuentra el archivo {VIDEO_FILE}")
        return

    print(f"🚀 Subiendo video a Gemini para análisis: {VIDEO_FILE}...")
    video_file = genai.upload_file(path=VIDEO_FILE)
    
    # Esperar a que el video sea procesado
    while video_file.state.name == "PROCESSING":
        print("⏳ Procesando video en la nube...", end="\r")
        time.sleep(2)
        video_file = genai.get_file(video_file.name)

    if video_file.state.name == "FAILED":
        print("❌ Error: Procesamiento de video fallido.")
        return

    print("\n🧠 Generando guion inteligente basado en el video...")
    model = genai.GenerativeModel("gemini-1.5-pro")
    
    prompt = """
    Analiza este video tutorial de 'Wolf Vision Pro'. 
    Escribe un guion de locución profesional en español que siga exactamente lo que sucede en pantalla.
    Divide el guion en exactamente 5 partes numeradas del 1 al 5.
    El tono debe ser premium, tecnológico y entusiasta.
    
    IMPORTANTE: Responde ÚNICAMENTE con un objeto JSON válido con este formato:
    {
      "scene1": "texto de la escena 1",
      "scene2": "texto de la escena 2",
      "scene3": "texto de la escena 3",
      "scene4": "texto de la escena 4",
      "scene5": "texto de la escena 5"
    }
    """

    response = model.generate_content([video_file, prompt])
    
    # Limpiar la respuesta para asegurar que es JSON puro
    json_text = response.text.strip()
    if "```json" in json_text:
        json_text = json_text.split("```json")[1].split("```")[0].strip()
    
    try:
        script = json.loads(json_text)
        print("✅ Guion generado exitosamente:")
        for scene, text in script.items():
            print(f"  [{scene}]: {text}")
    except Exception as e:
        print(f"❌ Error al parsear JSON de la IA: {e}")
        print(f"Respuesta cruda: {response.text}")
        return

    # Crear carpeta de salida
    os.makedirs(AUDIO_OUTPUT_DIR, exist_ok=True)

    print("\n🎙️ Generando archivos de audio con voz de IA...")
    for scene, text in script.items():
        output_path = os.path.join(AUDIO_OUTPUT_DIR, f"{scene}.mp3")
        print(f"  🔊 Generando {output_path}...")
        communicate = edge_tts.Communicate(text, VOICE, rate="-2%")
        await communicate.save(output_path)

    print("\n✨ ¡PROCESO COMPLETADO!")
    print(f"Los audios están en la carpeta '{AUDIO_OUTPUT_DIR}'.")
    print("Ya puedes renderizar tu video en Remotion.")

    # Limpiar archivo en la nube (opcional)
    genai.delete_file(video_file.name)

if __name__ == "__main__":
    if API_KEY == "TU_API_KEY_AQUI":
        print("⚠️ Por favor, pon tu GEMINI_API_KEY en el script o como variable de entorno.")
    else:
        asyncio.run(analyze_video_and_generate_audio())
