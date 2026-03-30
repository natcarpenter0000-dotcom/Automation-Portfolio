import time
import os
import pyperclip
import pyautogui
import pygetwindow as gw

# --- CONFIGURACIÓN DEL PUENTE WOLF VISION ULTIMATE ---
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_TO_CLAUDE = os.path.join(PROJECT_DIR, "MENSAJE_PARA_CLAUDE.txt")
FILE_FROM_CLAUDE = os.path.join(PROJECT_DIR, "RESPUESTA_DE_CLAUDE.txt")

def find_claude_window():
    # Buscamos ventanas que tengan "Claude" o "Opera" en el titulo
    windows = gw.getAllWindows()
    for w in windows:
        if "Claude" in w.title or "Opera" in w.title:
            return w
    return None

def talk_to_claude():
    print("🚀 PUENTE INTELIGENTE ACTIVO.")
    last_sent = ""
    
    while True:
        try:
            if os.path.exists(FILE_TO_CLAUDE):
                with open(FILE_TO_CLAUDE, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                
                if content and content != last_sent:
                    print(f"📥 Buscando navegador para enviar a Claude...")
                    target = find_claude_window()
                    
                    if target:
                        target.activate()
                        time.sleep(0.5)
                        pyperclip.copy(content)
                        
                        # Pegar y enviar
                        pyautogui.hotkey('ctrl', 'v')
                        time.sleep(0.2)
                        pyautogui.press('enter')
                        
                        last_sent = content
                        with open(FILE_TO_CLAUDE, "w", encoding="utf-8") as f: f.write("")
                        
                        print("⏳ Esperando respuesta (12 seg)...")
                        time.sleep(12)
                        
                        # Captura automatica (Ctrl+A, Ctrl+C)
                        pyautogui.hotkey('ctrl', 'a')
                        time.sleep(0.3)
                        pyautogui.hotkey('ctrl', 'c')
                        time.sleep(0.5)
                        
                        with open(FILE_FROM_CLAUDE, "w", encoding="utf-8") as f:
                            f.write(pyperclip.paste())
                        print("✅ Respuesta sincronizada con Gemini.")
                    else:
                        print("⚠️ No encontre la ventana de Claude/Opera. Abrela por favor.")
            
            time.sleep(2)
        except Exception as e:
            print(f"❌ Error: {e}")
            time.sleep(5)

if __name__ == "__main__":
    talk_to_claude()
