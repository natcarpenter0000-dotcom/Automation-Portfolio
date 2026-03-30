import cv2
import numpy as np
import onnxruntime as ort
import time
import os
import sys
import tkinter as tk
from tkinter import filedialog

# --- CONFIGURACIÓN ---
MODEL_PATH = r"c:\Users\natwolf\Desktop\60 fps\FluidaVision\engine\models\rife_small.onnx"
FALLBACK_PATH = r"c:\Users\natwolf\Downloads\rife_small.onnx"

if not os.path.exists(MODEL_PATH) and os.path.exists(FALLBACK_PATH):
    print("Encontrado modelo en Descargas. Usandolo...")
    MODEL_PATH = FALLBACK_PATH

def load_video_file():
    root = tk.Tk()
    root.withdraw()
    file_path = filedialog.askopenfilename(title="Selecciona un video para interpolar con IA", filetypes=[("Video files", "*.mp4;*.mkv;*.avi;*.mov")])
    return file_path

def interpolate_rife(session, frame0, frame1, target_h, target_w):
    h, w, c = frame0.shape
    
    # Preprocesamiento: Resize y Normalización
    img0 = cv2.resize(frame0, (target_w, target_h))
    img1 = cv2.resize(frame1, (target_w, target_h))
    
    img0 = (img0.transpose(2, 0, 1).astype(np.float32) / 255.0)[None]
    img1 = (img1.transpose(2, 0, 1).astype(np.float32) / 255.0)[None]
    
    # Inferencia
    inputs = {session.get_inputs()[0].name: img0, session.get_inputs()[1].name: img1}
    # RIFE 4.9 puede tener inputs adicionales como 'timestep', para 0.5 (mitad) suele ser implicito o 0.5
    # Intentaremos pasar solo las imagenes primero, que es lo estandar en wrappers simples
    
    try:
        output = session.run(None, inputs)[0]
    except Exception as e:
        # Algunos modelos requieren timestep explícito
        # print("Trying with timestep...")
        timestep = np.full((1, 1, target_h, target_w), 0.5, dtype=np.float32)
        try:
             # Este nombre de input varia, probamos suerte si falla el basico
             inputs[session.get_inputs()[2].name] = timestep
             output = session.run(None, inputs)[0]
        except:
            return None # Fallo critico

    # Postprocesamiento
    res = (output[0].transpose(1, 2, 0) * 255.0)
    res = np.clip(res, 0, 255).astype(np.uint8)
    res = cv2.resize(res, (w, h))
    return res

def main():
    if not os.path.exists(MODEL_PATH):
        print(f"ERROR CRÍTICO: No encuentro el cerebro en {MODEL_PATH}")
        input("Presiona enter para salir...")
        return

    print("--- MOTOR RIFE AI (ONNX DIRECTML) ---")
    print("Cargando modelo neuronal en GPU (esto puede tardar unos segundos)...")
    
    try:
        # Priorizar DirectML (AMD GPU)
        providers = ['DmlExecutionProvider', 'CPUExecutionProvider']
        session = ort.InferenceSession(MODEL_PATH, providers=providers)
        print("✅ Modelo cargado exitosamente.")
        
        # Obtener input shape esperado si es fijo, o definir uno dinamico
        # Para RIFE 4.9 suele ser flexible, pero multiplos de 32 son optimos.
        # Check input names
        input_names = [i.name for i in session.get_inputs()]
        print(f"Inputs del modelo: {input_names}")

    except Exception as e:
        print(f"❌ Error fatal cargando ONNX: {e}")
        input("Presiona enter...")
        return

    # Auto-detect video
    base_dir = os.path.dirname(os.path.abspath(__file__))
    potential_videos = [f for f in os.listdir(base_dir) if f.endswith(('.mp4', '.mkv', '.avi'))]
    
    if not potential_videos:
        print("❌ No encontré videos (.mp4/.mkv) en la carpeta FluidaVision.")
        print(f"Por favor pon un video en: {base_dir}")
        input("Presiona enter...")
        return
        
    video_path = os.path.join(base_dir, potential_videos[0])
    print(f"🎬 Video detectado: {potential_videos[0]}")

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("No se pudo abrir el video.")
        return

    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    # Target size para inferencia (Bajamos resolucion interna para velocidad en RX 550)
    # Una RX 550 sufrira con 1080p nativo en RIFE.
    # Recomendado: Procesar a 720p o menor, luego escalar.
    infer_scale = 0.5 # Procesar a la mitad de resolucion para velocidad
    target_h = int((height * infer_scale) // 32 * 32)
    target_w = int((width * infer_scale) // 32 * 32)
    if target_h < 128: target_h = 128
    if target_w < 128: target_w = 128
    
    print(f"Resolución Original: {width}x{height}")
    print(f"Resolución Inferencia (Performance): {target_w}x{target_h}")
    print("--- INICIANDO REPRODUCCIÓN A 60 FPS (IA) ---")
    print("Presiona 'q' para salir.")

    ret, frame_prev = cap.read()
    if not ret: return
    
    # Target FPS (Video original * 2 para suavidad)
    target_fps = fps * 2
    frame_duration = 1.0 / target_fps
    
    while True:
        loop_start = time.time()
        
        ret, frame_curr = cap.read()
        if not ret: 
            # Loop video or break
            break

        # 1. Mostrar Frame Original
        cv2.imshow('FluidaVision AI (RIFE ONNX)', frame_prev)
        if cv2.waitKey(1) & 0xFF == ord('q'): break
        
        # Esperar tiempo restante para Frame 1
        elapsed = time.time() - loop_start
        wait_time = frame_duration - elapsed
        if wait_time > 0:
            time.sleep(wait_time)
            
        loop_start_2 = time.time()

        # 2. Generar Frame Intermedio
        mid_frame = interpolate_rife(session, frame_prev, frame_curr, target_h, target_w)
        
        if mid_frame is not None:
             cv2.imshow('FluidaVision AI (RIFE ONNX)', mid_frame)
             if cv2.waitKey(1) & 0xFF == ord('q'): break
        
        # Esperar tiempo restante para Frame IA
        elapsed_2 = time.time() - loop_start_2
        wait_time_2 = frame_duration - elapsed_2
        if wait_time_2 > 0:
            time.sleep(wait_time_2)

        frame_prev = frame_curr

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
