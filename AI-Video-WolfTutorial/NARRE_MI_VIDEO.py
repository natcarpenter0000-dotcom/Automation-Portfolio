import google.generativeai as genai
import edge_tts
import asyncio
import os
import time

# --- CONFIGURACIÓN ---
# 1. PEGA TU API KEY AQUÍ:
API_KEY = os.environ.get("GEMINI_API_KEY", "TU_API_KEY_AQUI")
# 2. NOMBRE DE TU VIDEO RECIÉN HECHO:
VIDEO_ENTRADA = "wolf_tutorial.mp4" 
# 3. NOMBRE DEL VIDEO FINAL CON VOZ:
VIDEO_SALIDA = "WOLF_TUTORIAL_NARRADO.mp4"

genai.configure(api_key=API_KEY)

async def crear_tutorial_narrado():
    if not os.path.exists(VIDEO_ENTRADA):
        print(f"❌ Error: No encuentro el video '{VIDEO_ENTRADA}' en esta carpeta.")
        return

    print(f"🧠 Gemini está analizando tu video '{VIDEO_ENTRADA}' para entender el tutorial...")
    video_upload = genai.upload_file(path=VIDEO_ENTRADA)
    
    while video_upload.state.name == "PROCESSING":
        print("  ⏳ Procesando video...", end="\r")
        time.sleep(2)
        video_upload = genai.get_file(video_upload.name)

    print("\n✍️ Escribiendo guion de narración profesional...")
    model = genai.GenerativeModel("gemini-1.5-pro")
    
    prompt = """
    Actúa como un narrador de tutoriales de software profesional.
    Mira este video de 'Wolf Vision Pro' y escribe una narración continua que explique paso a paso lo que sucede.
    El tono debe ser amable, claro y de alta tecnología. 
    Asegúrate de que la duración del texto sea adecuada para el video disponible.
    Devuelve SOLAMENTE el texto de la narración en español, sin introducciones ni etiquetas.
    """

    response = model.generate_content([video_upload, prompt])
    guion = response.text.strip()
    
    print("-" * 30)
    print("GUION GENERADO POR IA:")
    print(guion)
    print("-" * 30)

    print("🎙️ Generando la voz de IA (es-MX-JorgeNeural)...")
    audio_temp = "narracion_temp.mp3"
    communicate = edge_tts.Communicate(guion, "es-MX-JorgeNeural", rate="-2%")
    await communicate.save(audio_temp)

    print("🎬 Fusionando narración con video original...")
    # Usamos FFmpeg para unir el video con el audio.
    # -c:v copy mantiene la calidad original del video.
    # -shortest corta al final del video si el audio es más largo.
    comando_ffmpeg = f'ffmpeg -i "{VIDEO_ENTRADA}" -i "{audio_temp}" -c:v copy -map 0:v:0 -map 1:a:0 -y -shortest "{VIDEO_SALIDA}"'
    
    intentos_ffmpeg = os.system(comando_ffmpeg)
    
    if intentos_ffmpeg == 0:
        print(f"\n✨ ¡ÉXITO! Tu tutorial narrado ya está listo: {VIDEO_SALIDA}")
        # Opcional: limpiar archivos temporales
        if os.path.exists(audio_temp): os.remove(audio_temp)
    else:
        print("\n❌ Error al usar FFmpeg. Asegúrate de tenerlo instalado (winget install ffmpeg).")
    
    # Limpiar video de la nube
    genai.delete_file(video_upload.name)

if __name__ == "__main__":
    if API_KEY == "TU_API_KEY_AQUI":
        print("⚠️ Por favor, pon tu API KEY en el script para que Gemini pueda ver tu video.")
    else:
        asyncio.run(crear_tutorial_narrado())
