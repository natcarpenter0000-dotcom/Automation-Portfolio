import os
import winreg

# --- SCRIPT DE VINCULACIÓN MAESTRA DE IA (PORTABLE REGISTRY) ---

def register_portable_vs():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    vs_path = os.path.join(script_dir, "_tools", "SVP_CORE")
    dll_path = os.path.join(vs_path, "vapoursynth.dll")

    if not os.path.exists(dll_path):
        print(f"❌ ERROR: Corazón de IA no encontrado en {vs_path}")
        return

    print(f"🧠 Localizando Motor de IA en: {vs_path}")

    # Claves de Registro que MPC-HC busca para despertar a VapourSynth
    keys = [
        (winreg.HKEY_CURRENT_USER, r"Software\VapourSynth"),
        (winreg.HKEY_LOCAL_MACHINE, r"Software\VapourSynth") # Puede requerir Admin
    ]

    for root, path in keys:
        try:
            key = winreg.CreateKeyEx(root, path, 0, winreg.KEY_WRITE | winreg.KEY_WOW64_64KEY)
            winreg.SetValueEx(key, "Path", 0, winreg.REG_SZ, vs_path)
            winreg.SetValueEx(key, "CorePath", 0, winreg.REG_SZ, dll_path)
            winreg.CloseKey(key)
            print(f"✅ Vínculo creado en: {path}")
        except Exception as e:
            print(f"⚠️ No se pudo escribir en {root}: {e} (Probablemente falta Admin)")

if __name__ == "__main__":
    register_portable_vs()
