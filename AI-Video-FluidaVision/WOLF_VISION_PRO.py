import sys # NÚCLEO DE RUTAS
import io
import os

# FORZAR UTF-8 EN CONSOLA (Fix cp1252 PyInstaller/Inno y NoneType en Windowed Mode)
class DummyStream: 
    def write(self, *args, **kwargs): pass
    def flush(self, *args, **kwargs): pass

try:
    if sys.stdout is not None:
        if hasattr(sys.stdout, 'buffer'): sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    else: sys.stdout = DummyStream()
    
    if sys.stderr is not None:
        if hasattr(sys.stderr, 'buffer'): sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    else: sys.stderr = DummyStream()
except Exception: pass

os.environ['PYTHONIOENCODING'] = 'utf-8'

import webview
import subprocess
import threading
import webbrowser
import datetime
import hashlib
import uuid
import socket
import configparser
import winreg # PERSISTENCIA EN WINDOWS
import base64 # OFUSCACIÓN DE DATOS
import requests # CONEXIÓN CON LA NUBE

# --- RUTAS ABSOLUTAS DINÁMICAS (WOLF VISION PRO) ---
if getattr(sys, 'frozen', False):
    # CLIENTE FINAL: Si estamos ejecutando el .exe compilado (WolfVision_Pro.exe)
    base_path = os.path.dirname(sys.executable)
    # PyInstaller extrae el HTML embebido en una carpeta temporal llamada _MEIPASS
    html_dir = sys._MEIPASS
else:
    # DESARROLLO LOCAL: Si estamos ejecutando el script .py
    base_path = os.path.dirname(os.path.abspath(__file__))
    if "FluidaVision" not in base_path:
        base_path = r"C:\Users\natwolf\Desktop\60 fps\FluidaVision"
    html_dir = base_path


mpv_path = os.path.join(base_path, "_tools", "SVP_CORE", "mpv.exe")
vpy_script = os.path.join(base_path, "engine", "motion.vpy")
vpy_fast_script = os.path.join(base_path, "engine", "wolf_fast.vpy")

# Rutas seguras de usuario (Para evitar errores de escritura en C:\Program Files)
WOLF_APPDATA = os.path.join(os.getenv('APPDATA'), "WolfVisionPro")
try:
    os.makedirs(WOLF_APPDATA, exist_ok=True)
except:
    pass

# La ruta ahora apunta a tu nueva carpeta 'WolfEngine' dentro de herramientas
splash_path = os.path.join(base_path, "_tools", "WolfEngine", "WolfEngine_64.exe")
# La ruta ahora apunta a la ruta de AppData para que siempre tenga permisos de escritura y lectura.
premium_config_path = os.path.join(WOLF_APPDATA, "premium_config.ini")

# Rutas críticas de licencia al directorio de AppData
trial_log_path = os.path.join(WOLF_APPDATA, ".wolf_sys.log")
key_path = os.path.join(WOLF_APPDATA, "activation.key")

SALT = "WOLF_VISION_ULTRA_PROTECTION_2026" # Semilla para licencias
FIREBASE_URL = "https://wolfvisionsync-default-rtdb.firebaseio.com"  # Base de datos en la nube
class MediaInterfaceApi:
    def __init__(self):
        self._window = None
        self.engine_mode = "splash"
        self.current_file = None
        self.is_locked = False
        self.is_premium = False # Bandera de estado premium
        self.quality_level = "estandar"
        self.hw_info = {}  # Almacén de info de hardware detectada
        self.hwid = self.generate_hwid()
        print(f"[WOLF] ID UNICO: {self.hwid}")
        
        # 0. Verificación Ultra Rápida de Nube en segundo plano (No bloquea el arranque si no hay internet)
        threading.Thread(target=self.verify_cloud_status, daemon=True).start()
        
        self.check_license()
        
        # Hilo de vigilancia de pagos (Mantener activo por si paga con el app abierta)
        threading.Thread(target=self.cloud_sync_loop, daemon=True).start()

    def generate_hwid(self):
        """Genera un ID único e invariable basado en el hardware físico."""
        try:
            # Opción 1: Intentar leer el UUID de la placa madre (Método Win11 Ready)
            output = subprocess.check_output(
                ["powershell", "-command", "(Get-WmiObject Win32_ComputerSystemProduct).UUID"],
                creationflags=subprocess.CREATE_NO_WINDOW,
                timeout=5
            ).decode().strip()
            if output and len(output) > 10 and output != "FFFFFFFF-FFFF-FFFF-FFFF-FFFFFFFFFFFF":
                return hashlib.md5(output.encode()).hexdigest()
        except Exception:
            pass
        
        try:
            # Opción 2: Intentar leer el número de serie del disco C: (Agnóstico al idioma)
            output = subprocess.check_output(
                ["powershell", "-command", "(Get-WmiObject Win32_LogicalDisk -Filter 'DeviceID=\"C:\"').VolumeSerialNumber"],
                creationflags=subprocess.CREATE_NO_WINDOW,
                timeout=5
            ).decode().strip()
            if output:
                return hashlib.md5(output.encode()).hexdigest()
        except:
            pass
            
        # Opción 3 (Respaldo): Volver al MAC Address si todo lo demás falla
        return str(uuid.getnode())

    def verify_cloud_status(self):
        """Consulta rápida para saltarse el mensaje de Trial si ya pagó."""
        try:
            url = f"{FIREBASE_URL}/users/{self.hwid}.json"
            response = requests.get(url, timeout=5)
            if response.status_code == 200 and response.json():
                status = response.json().get('status')
                if status == 'paid':
                    self.activate_premium_remotely()
                    return True
        except Exception as e:
            print(f"[!] ERROR DE SINCRONIZACION: {e}")
        return False

    def login_with_email(self, email):
        """Intenta loguearse utilizando un correo registrado y pagado en Firebase."""
        if not email or "@" not in email:
            if self._window: self._window.evaluate_js("alert('Por favor introduce un correo electrónico válido.');")
            return
            
        self._status("VERIFICANDO CORREO EN SERVIDOR...")
        
        # Limpiamos el email para Firebase (Firebase no permite puntos en las llaves)
        safe_email = email.strip().lower().replace('.', ',')
        
        try:
            url = f"{FIREBASE_URL}/emails/{safe_email}.json"
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200 and response.json():
                data = response.json()
                if data.get('status') == 'paid':
                    self.activate_premium_remotely()
                    # Vincular este HWID al correo en el futuro
                    requests.put(f"{FIREBASE_URL}/users/{self.hwid}.json", json={'status': 'paid'}, timeout=10)
                    if self._window:
                        self._window.evaluate_js("alert('✅ LOGIN EXITOSO: Bienvenido a WOLF VISION PRO ELITE.');")
                        self._window.evaluate_js("try { closePremiumVault(); } catch(e){}")
                        self._window.evaluate_js("try { closeLoginModal(); } catch(e){}")
                    return True
                else:
                    if self._window: self._window.evaluate_js(f"alert('❌ EL CORREO {email} AÚN NO CUENTA CON UNA SUSCRIPCIÓN ACTIVA.');")
            else:
                if self._window: self._window.evaluate_js(f"alert('❌ CORREO NO ENCONTRADO O SIN PAGO REGISTRADO.');")
        except Exception as e:
            if self._window: self._window.evaluate_js(f"alert('❌ ERROR AL CONECTAR AL SERVIDOR.');")
            
        self._status("LOGIN FALLIDO")
        return False

    def set_window(self, window):
        self._window = window
        # Sincronización de UI con Retraso (Para esperar a que cargue el HTML)
        def sync_ui():
            import time
            time.sleep(2) # Esperar a que el DOM cargue
            
            # 1. Sincronizar estado Premium
            if self.is_premium:
                try:
                    self._window.evaluate_js("document.getElementById('premiumBtn').innerText = 'WOLF PREMIUM: ACTIVO ✅'")
                    self._window.evaluate_js("document.getElementById('premiumBtn').style.borderColor = '#0df259'")
                    self._window.evaluate_js("document.getElementById('premiumBtn').style.color = '#0df259'")
                    self._window.evaluate_js("updateIntel('WOLF PREMIUM: SISTEMA ACTIVADO')")
                except: pass
            
            # 2. Ejecutar auto-diagnóstico de salud
            self.run_diagnostics()
            
            # 3. Auto-Detectar hardware y seleccionar el mejor motor
            self.auto_detect_hardware()
            
            # 4. Lanzar tutorial de introducción si es primera vez
            self.play_tutorial_if_first_time()
                
        threading.Thread(target=sync_ui, daemon=True).start()

    def play_tutorial_if_first_time(self):
        """Dispara el video tutorial de bienvenida a 60 FPS si el usuario entra por primera vez."""
        tutorial_flag = os.path.join(WOLF_APPDATA, "tutorial_played.dat")
        tutorial_video = os.path.join(base_path, "engine", "wolf_tutorial.mp4")
        
        if not os.path.exists(tutorial_flag) and os.path.exists(tutorial_video):
            self._status("REPRODUCIENDO TUTORIAL DE BIENVENIDA... 🎬")
            print(f"📡 WOLF START: Lanzando tutorial de bienvenida con MPV...")
            try:
                # Lanzar el tutorial en ventana completa encima de la UI usando MPV
                cmd = [
                    mpv_path,
                    tutorial_video,
                    "--fullscreen",
                    "--ontop",
                    "--keep-open=no",
                    "--force-window=yes"
                ]
                subprocess.run(cmd)
                
                # Marcar como visto para futuras ejecuciones
                with open(tutorial_flag, "w") as f:
                    f.write("1")
                
                self._status("¡BIENVENIDO A WOLF VISION PRO!")
            except Exception as e:
                print("Error reproduciendo tutorial:", e)

    def run_diagnostics(self):
        """Verifica que todos los motores estén instalados antes de iniciar."""
        errores = []
        if not os.path.exists(mpv_path): errores.append("MPV (Wolf IA/FAST)")
        if not os.path.exists(splash_path): errores.append("WolfEngine (WOLF SAFE)")
        
        if errores:
            msg = f"ATENCIÓN: Faltan los siguientes motores: {', '.join(errores)}. Reinstale la aplicación."
            self._status(msg)
            print(f"⚠️ {msg}")
            if self._window:
                alert_msg = f"ATENCIÓN: Faltan componentes críticos:\\n\\n" + "\\n".join(errores) + "\\n\\nPor favor, reinstala el programa para asegurar su funcionamiento."
                self._window.evaluate_js(f"alert('{alert_msg}');")

    def select_file(self):
        try:
            file_types = ('Video files (*.mp4;*.mkv;*.avi;*.mov)', 'All files (*.*)')
            result = self._window.create_file_dialog(
                webview.OPEN_DIALOG, allow_multiple=False, file_types=file_types)
            if result:
                self.current_file = result[0]
                self.play_video(result[0])
                return result[0]
        except Exception as e:
            print(f"Error selección: {e}")
        return None

    def drop_file(self, path):
        if path and os.path.exists(path):
            self.current_file = path
            self.play_video(path)
        else:
            self._status("ERROR: RUTA DE ARCHIVO NO VALIDA")

    def set_engine(self, mode):
        if mode == "auto":
            self.auto_detect_hardware()
            return
        self.engine_mode = mode
        print(f"📡 VISION SIGNAL: Cambiando a modo {mode.upper()}")
        if mode == "splash":
            self._status("Motor: WOLF SAFE (MOTION²)")
        elif mode == "vapour":
            self._status("Motor: WOLF IA (VAPOURSYNTH)")
        elif mode == "wolf_fast":
             self._status("Motor: WOLF FAST (SVP LITE / MPV)")

    def check_engine_setup(self):
        """Verifica si el motor Wolf (Splash Portable) está en su lugar."""
        print(f"[WOLF] BUSCANDO MOTOR EN: {splash_path}")
        if not os.path.exists(splash_path):
            print("[!] ADVERTENCIA: Motor de fluidez no encontrado en _tools/WolfEngine")
            self._status("WOLF ENGINE: DESCONECTADO")
            return False
        else:
            print("[OK] MOTOR WOLF DETECTADO Y CARGADO.")
            self._status("Motor Wolf: Activo")
        return True

    def _download_and_install_splash(self):
        # Eliminamos esta función porque ya no necesitamos instalar nada
        pass

    def auto_detect_hardware(self):
        """Escanea GPU, CPU y RAM del sistema para elegir el mejor motor automáticamente.
        Usa métodos INSTANTÁNEOS (Registro de Windows + Python nativo) en vez de WMI/PowerShell."""
        print("🔍 [WOLF AUTO-DETECT] Escaneando hardware del sistema...")
        self._status("ESCANEANDO HARDWARE...")
        
        gpu_name = "Desconocida"
        gpu_vram_mb = 0
        gpu_brand = "unknown"  # nvidia, amd, intel
        cpu_cores = 2
        ram_gb = 4
        
        # 1. DETECTAR GPU (Desde el Registro de Windows - INSTANTÁNEO)
        try:
            import winreg
            reg_path = r"SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}\0000"
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, reg_path, 0, winreg.KEY_READ)
            try:
                gpu_name = winreg.QueryValueEx(key, "DriverDesc")[0]
            except:
                try:
                    gpu_name = winreg.QueryValueEx(key, "Device Description")[0]
                except: pass
            
            # Detectar VRAM desde el registro
            try:
                # HardwareInformation.qwMemorySize (bytes, 8 bytes QWORD)
                vram_bytes = winreg.QueryValueEx(key, "HardwareInformation.qwMemorySize")[0]
                gpu_vram_mb = vram_bytes // (1024 * 1024)
            except:
                try:
                    # Fallback: HardwareInformation.MemorySize (DWORD, 4 bytes)
                    vram_bytes = winreg.QueryValueEx(key, "HardwareInformation.MemorySize")[0]
                    if isinstance(vram_bytes, bytes):
                        gpu_vram_mb = int.from_bytes(vram_bytes[:4], 'little') // (1024 * 1024)
                    else:
                        gpu_vram_mb = vram_bytes // (1024 * 1024)
                except: pass
            
            winreg.CloseKey(key)
            
            # Clasificar marca de GPU
            if gpu_name != "Desconocida":
                name_lower = gpu_name.lower()
                if "nvidia" in name_lower or "geforce" in name_lower or "gtx" in name_lower or "rtx" in name_lower:
                    gpu_brand = "nvidia"
                elif "amd" in name_lower or "radeon" in name_lower or "rx " in name_lower:
                    gpu_brand = "amd"
                elif "intel" in name_lower or "uhd" in name_lower or "iris" in name_lower or "hd graphics" in name_lower:
                    gpu_brand = "intel"
        except Exception as e:
            print(f"⚠️ [AUTO-DETECT] Error detectando GPU: {e}")
        
        # 2. DETECTAR NÚMERO DE HILOS DEL CPU (Python nativo - INSTANTÁNEO)
        try:
            cpu_cores = os.cpu_count() or 2
        except:
            cpu_cores = 2
        
        # 3. DETECTAR RAM TOTAL (ctypes - INSTANTÁNEO, sin PowerShell)
        try:
            import ctypes
            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]
            meminfo = MEMORYSTATUSEX()
            meminfo.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(meminfo))
            ram_gb = round(meminfo.ullTotalPhys / (1024**3))
        except Exception as e:
            print(f"⚠️ [AUTO-DETECT] Error detectando RAM: {e}")
        
        # Guardar info detectada
        self.hw_info = {
            "gpu": gpu_name, "gpu_brand": gpu_brand, "vram_mb": gpu_vram_mb,
            "cpu_cores": cpu_cores, "ram_gb": ram_gb
        }
        
        print(f"🖥️ [HARDWARE] GPU: {gpu_name} ({gpu_brand.upper()}) | VRAM: {gpu_vram_mb}MB")
        print(f"🖥️ [HARDWARE] CPU: {cpu_cores} hilos | RAM: {ram_gb}GB")
        
        # 4. DECISIÓN INTELIGENTE DEL MOTOR
        best_engine = "wolf_fast"  # Por defecto: MPV ligero (funciona en todo)
        reason = ""
        
        # TIER 1: GPU dedicada potente (NVIDIA/AMD con 4GB+ VRAM y 8GB+ RAM) → WOLF IA
        if gpu_brand in ["nvidia", "amd"] and gpu_vram_mb >= 3500 and ram_gb >= 8 and cpu_cores >= 4:
            if os.path.exists(mpv_path):
                best_engine = "vapour"
                reason = f"GPU dedicada {gpu_name} con {gpu_vram_mb}MB VRAM"
        
        # TIER 2: GPU media con recursos decentes → WOLF FAST (MPV + interpolación)
        elif gpu_brand in ["nvidia", "amd"] and gpu_vram_mb >= 1500 and ram_gb >= 6:
            if os.path.exists(mpv_path):
                best_engine = "wolf_fast"
                reason = f"GPU media {gpu_name}, modo optimizado"
        
        # TIER 3: PC con 6GB+ RAM y GPU integrada → WOLF SAFE (Splash Motion2)
        # Splash necesita mínimo 6GB RAM para correr bien
        elif ram_gb >= 6 and cpu_cores >= 4:
            best_engine = "splash"
            reason = f"GPU integrada con {ram_gb}GB RAM, Splash compatible"
        
        # TIER 4: PC ULTRA-BAJA (<6GB RAM, CPU débil) → WOLF LITE (MPV básico)
        # Splash NO corre en PCs con poca RAM (ej: AMD A4, 4GB RAM)
        # MPV sí corre = reproduce video normal sin efectos pesados
        else:
            if os.path.exists(mpv_path):
                best_engine = "wolf_lite"
                reason = f"PC de bajos recursos ({ram_gb}GB RAM, {cpu_cores} hilos) - modo ligero"
            else:
                best_engine = "splash"
                reason = f"Recursos limitados, sin MPV disponible"
        
        # Verificar que el motor seleccionado realmente exista
        if best_engine in ["vapour", "wolf_fast", "wolf_lite"] and not os.path.exists(mpv_path):
            best_engine = "splash"
            reason = "MPV no disponible, usando motor seguro"
        if best_engine == "splash" and not os.path.exists(splash_path):
            if os.path.exists(mpv_path):
                best_engine = "wolf_lite"
                reason = "Splash no disponible, usando MPV ligero"
        
        self.engine_mode = best_engine
        self.detected_ram_gb = ram_gb  # Guardar para ajustar Splash config
        
        # Nombres amigables
        engine_names = {
            "vapour": "WOLF IA (MÁXIMA CALIDAD)",
            "wolf_fast": "WOLF FAST (OPTIMIZADO)",
            "splash": "WOLF SAFE (MOTION²)",
            "wolf_lite": "WOLF LITE (LIGERO)"
        }
        engine_label = engine_names.get(best_engine, best_engine.upper())
        
        print(f"🎯 [AUTO-DETECT] Motor seleccionado: {engine_label} | Razón: {reason}")
        self._status(f"🎯 AUTO: {engine_label} | {gpu_name}")
        
        # Actualizar la UI para mostrar el motor seleccionado
        if self._window:
            try:
                js_update = f"""
                try {{
                    var btns = document.querySelectorAll('.engine-btn, [data-engine]');
                    btns.forEach(function(b) {{ b.classList.remove('active'); }});
                    var sel = document.querySelector('[data-engine="{best_engine}"]');
                    if (sel) sel.classList.add('active');
                }} catch(e) {{}}
                try {{
                    updateIntel('🎯 AUTO-DETECT: {engine_label} | GPU: {gpu_name} | RAM: {ram_gb}GB');
                }} catch(e) {{}}
                """
                self._window.evaluate_js(js_update)
            except Exception:
                pass
        
        return best_engine

    def control_video(self, action, value=None):
        """Controla el reproductor externo mediante atajos de teclado del sistema."""
        import ctypes
        
        # Mapa de teclas estándar para la mayoría de reproductores
        key_map = {
            "toggle": 0x20,   # SPACE (Play/Pause)
            "stop": 0x53,     # S (Stop en la mayoría)
            "back": 0x25,     # LEFT ARROW
            "forward": 0x27,  # RIGHT ARROW
        }

        if action == "stop":
            # Si es stop, intentamos cerrar los procesos conocidos
            subprocess.run(["taskkill", "/IM", "WolfEngine_64.exe", "/F"],
                creationflags=subprocess.CREATE_NO_WINDOW,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self._status("VIDEO DETENIDO")
            return

        key = key_map.get(action)
        if key:
            # Mandamos la tecla al sistema (Cualquier reproductor activo la recibirá)
            ctypes.windll.user32.keybd_event(key, 0, 0, 0) # Key Down
            ctypes.windll.user32.keybd_event(key, 0, 2, 0) # Key Up
            print(f"[WOLF_CONTROL] Mandando {action.upper()}")

    def play_video(self, path):
        if not path: return

        # AUTO-LIMPIEZA DE PROCESOS ZOMBIES: Cerramos cualquier instancia previa antes de lanzar una nueva.
        # Esto evita que el motor se trabe o que Windows bloquee el acceso al archivo.
        try:
            import subprocess
            subprocess.run("taskkill /F /IM WolfEngine_64.exe /T", shell=True, capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
            subprocess.run("taskkill /F /IM mpv.exe /T", shell=True, capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
        except:
            pass

        if self.is_locked:
            self._status("ERROR: PERIODO DE PRUEBA EXPIRADO")
            self._window.evaluate_js("showTrialExpired()")
            return
        abs_path = os.path.abspath(path)

        if self.engine_mode in ["vapour", "wolf_fast"]:
            # MODO WOLF IA / FAST -> USA MPV
            if not os.path.exists(mpv_path):
                self._status("Error: MPV no encontrado")
                return
            
            vpy_f = vpy_script.replace("\\", "/")
            vid_f = abs_path.replace("\\", "/")
            self._status(f"REPRODUCIENDO: {os.path.basename(abs_path)}")
            
            # Configuraciones base de Vapour/MPV
            cmd = [
                mpv_path, abs_path,
                f"--vf=vapoursynth:file=\"{vpy_f}\"",
                "--fs",
                "--osd-level=0", # OCULTAR INTERFAZ ORIGINAL
                "--hwdec=auto",
                "--vd-queue-enable=yes"
            ]

            # Inyección INMERSIVA de calidad real (Solo aplica para IA, Wolf Fast es fijo)
            if self.engine_mode == "vapour":
                if self.quality_level == "suave":
                    cmd.extend(["--scale=bilinear", "--cscale=bilinear", "--dscale=bilinear"])
                elif self.quality_level == "ultra":
                    cmd.extend([
                        "--profile=gpu-hq", 
                        "--scale=ewa_lanczossharp", 
                        "--cscale=ewa_lanczossharp", 
                        "--video-sync=display-resample", 
                        "--tscale=oversample", 
                        "--interpolation"
                    ])
                else:
                    cmd.extend(["--scale=spline36", "--cscale=spline36", "--video-sync=audio"])

            stealth_flags = subprocess.HIGH_PRIORITY_CLASS | subprocess.CREATE_NO_WINDOW
            subprocess.Popen(cmd, cwd=os.path.dirname(mpv_path), creationflags=stealth_flags, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        elif self.engine_mode == "splash":
            # MODO WOLF SAFE -> USA SPLASH
            if not os.path.exists(splash_path):
                self._status("ERROR: MOTOR NO INSTALADO")
                return
            self._status(f"WOLF SAFE ENGINE: {os.path.basename(abs_path)}")
            
            # CERRAR cualquier instancia previa de Splash (para que no pise el registro/ini)
            try:
                import time
                subprocess.run(["taskkill", "/F", "/IM", "WolfEngine_64.exe", "/T"], 
                    creationflags=subprocess.CREATE_NO_WINDOW, 
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
                time.sleep(1.0)
            except: pass
            
            # INYECTAR CONFIGURACIÓN ÉLITE (WOLF SAFE)
            try:
                import winreg
                
                # 1. ESCRIBIR CONFIG2.INI DIRECTAMENTE (Sin configparser, formato exacto de Splash)
                # configparser agrega espacios "Key = Value" pero Splash necesita "Key=Value"
                mirillis_dir = os.path.join(os.getenv('LOCALAPPDATA'), "Mirillis")
                os.makedirs(mirillis_dir, exist_ok=True)
                config_file = os.path.join(mirillis_dir, "config2.ini")
                
                # Leer archivo existente para preservar valores que no tocamos
                existing_lines = {}
                if os.path.exists(config_file):
                    try:
                        with open(config_file, "r", encoding='utf-8') as f:
                            for line in f:
                                line = line.strip()
                                if "=" in line and not line.startswith("["):
                                    k, v = line.split("=", 1)
                                    existing_lines[k] = v
                    except: pass
                
                # Valores WOLF VISION PRO (Configuración Élite de Nat Wolf)
                wolf_config = {
                    "UseMotion2": "1",
                    "Motion2Value": "10",
                    "UseDetailBoost": "1",
                    "DetailBoostValue": "7",
                    "UseLightBoost": "1",
                    "LightBoostValue": "6",
                    "UseAudioBoost": "1",
                    "AudioBoostValue": "100",
                    "UseGPU": "1",
                    "VideoQuality": "1",
                    "CheckForUpdates": "0",
                    "ThemeID": "splash_theme_greenlemon.dll",
                    "Motion2Ultra": "1",
                    "Motion2AutoDEI": "1",
                }
                
                # Fusionar: nuestros valores PISAN los existentes
                existing_lines.update(wolf_config)
                
                # Escribir en formato EXACTO de Splash: [Splash]\nKey=Value (SIN ESPACIOS)
                with open(config_file, "w", encoding='utf-8') as f:
                    f.write("[Splash]\n")
                    for k, v in existing_lines.items():
                        f.write(f"{k}={v}\n")
                
                print("🛡️ config2.ini: Motion2Value=10, DetailBoostValue=7 inyectados (formato nativo).")
                
                # 2. ACTUALIZAR REGISTRO WINDOWS (Instrucciones Directas del Sistema)
                reg_path = r"Software\Mirillis\Splash"
                # KEY_SET_VALUE evita el bloqueo (Causa del error en Win11/10)
                key = winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, reg_path, 0, winreg.KEY_SET_VALUE)
                install_dir = os.path.dirname(splash_path) + "\\"
                winreg.SetValueEx(key, "InstallDir", 0, winreg.REG_SZ, install_dir)
                winreg.SetValueEx(key, "ThemeID", 0, winreg.REG_SZ, "splash_theme_greenlemon.dll")
                winreg.SetValueEx(key, "Motion2Ultra", 0, winreg.REG_SZ, "1")
                winreg.SetValueEx(key, "Motion2AutoDEI", 0, winreg.REG_SZ, "1")
                winreg.SetValueEx(key, "CheckUpdates", 0, winreg.REG_SZ, "0")
                winreg.SetValueEx(key, "AutoUpdate", 0, winreg.REG_SZ, "0")
                winreg.SetValueEx(key, "UseGPUdecode", 0, winreg.REG_DWORD, 1)
                winreg.SetValueEx(key, "UseGPUencode", 0, winreg.REG_DWORD, 1)
                winreg.CloseKey(key)
                
                print("🛡️ Wolf Vision Pro: Inyección INI + Registro Élite aplicada.")
            except Exception as e:
                print(f"⚠️ Error inyectando hardware/config: {e}")
            
            # Iniciar Splash
            subprocess.Popen([splash_path, abs_path], cwd=os.path.dirname(splash_path), creationflags=subprocess.CREATE_NO_WINDOW, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def set_quality(self, level): 
        self.quality_level = level
        self._status(f"Calidad: {level.upper()}")
    def open_url(self, url): webbrowser.open(url)
    def send_email(self): webbrowser.open("mailto:natcarpenter0000@gmail.com")
    def verify_security(self):
        """Calcula el HASH del motor y abre el reporte de seguridad en VirusTotal."""
        import hashlib
        self._status("CALCULANDO ADN DEL MOTOR...")
        
        try:
            if not os.path.exists(splash_path):
                self._status("MOTOR NO ENCONTRADO PARA ESCANEO")
                return

            # Calculamos el SHA-256 (Huella digital única del archivo)
            sha256_hash = hashlib.sha256()
            with open(splash_path, "rb") as f:
                for byte_block in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(byte_block)
            
            file_hash = sha256_hash.hexdigest()
            print(f"🛡️ WOLF SECURITY: Hash detectado: {file_hash}")
            
            # Abrimos VirusTotal con el reporte de este hash
            url = f"https://www.virustotal.com/gui/file/{file_hash}"
            webbrowser.open(url)
            self._status("REPORTE DE SEGURIDAD ABIERTO")
        except Exception as e:
            print(f"Error en escaneo: {e}")
            self._status("ERROR EN VERIFICACIÓN")

    def open_smartscreen_guide(self):
        """Dispara el modal interno de confianza en la interfaz."""
        if self._window:
            self._window.evaluate_js("openTrustGuide()")
            self._status("GUÍA DE CONFIANZA ACTIVA")

    def get_premium_data(self):
        """Lee los datos de la tarjeta desde el archivo .ini"""
        if not os.path.exists(premium_config_path):
            return {"number": "SIN CONFIGURAR", "holder": "N/A", "exp": "N/A"}
        
        try:
            import configparser
            config = configparser.ConfigParser()
            config.read(premium_config_path, encoding="utf-8")
            return {
                "number": config.get("CARD_DETAILS", "card_number", fallback="5555 **** **** 8888"),
                "holder": config.get("CARD_DETAILS", "card_holder", fallback="NAT WOLF"),
                "exp": config.get("CARD_DETAILS", "expiration", fallback="12/28")
            }
        except:
            return {"number": "ERROR LECTURA", "holder": "ERR", "exp": "ERR"}

    def open_premium_config(self):
        """Abre el archivo .ini para que el usuario cambie su tarjeta"""
        if not os.path.exists(premium_config_path):
            try:
                with open(premium_config_path, "w", encoding="utf-8") as f:
                    f.write("[CARD_DETAILS]\ncard_number=5555 **** **** 8888\ncard_holder=WOLF ELITE\nexpiration=12/28\n")
            except Exception as e:
                print(f"Error creando config: {e}")
                
        if os.path.exists(premium_config_path):
            os.startfile(premium_config_path)
            self._status("CONFIGURACIÓN DE TARJETA ABIERTA")
        else:
            self._status("ERROR: NO SE PUDO CREAR ARCHIVO")

    def check_license(self):
        """SEGURIDAD ELITE: Verifica trial con triple persistencia y anti-rollback."""
        # BYPASS DESARROLLADOR (natwolf)
        import getpass
        if getpass.getuser().lower() == "natwolf":
            self.is_locked = False
            self.is_premium = True
            print("WOLF PREMIUM DETECTADO (BYPASS DESARROLLADOR).")
            return

        # Se remueve la definición local de key_path por usar la global.
        reg_path = r"Software\WolfVisionPro"
        # Ruta fantasma en AppData
        hidden_path = os.path.join(os.getenv('APPDATA'), "Microsoft", "Windows", "WebCache", "sys_wolf_cache.dat")
        os.makedirs(os.path.dirname(hidden_path), exist_ok=True)
        
        # 1. Comprobar si es Premium (Activación por Key)
        if os.path.exists(key_path):
            with open(key_path, "r") as f:
                try:
                    stored_key = f.read().strip()
                    expected_key = hashlib.sha256((self.hwid + SALT).encode()).hexdigest()
                    if stored_key == expected_key:
                        self.is_locked = False
                        print("WOLF PREMIUM DETECTADO.")
                        return
                except: pass

        # 2. Recuperar Fecha de Inicio de las 3 fuentes (Archivo, Registro, AppData)
        trial_start_ts = None
        last_run_ts = 0.0

        # Fuente A: Registro
        try:
            reg_key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, reg_path)
            data_raw, _ = winreg.QueryValueEx(reg_key, "ConfigData")
            decoded = base64.b64decode(data_raw).decode().split('|')
            trial_start_ts = float(decoded[0])
            last_run_ts = float(decoded[1])
            winreg.CloseKey(reg_key)
        except: pass

        # Fuente B: AppData Oculto
        if not trial_start_ts and os.path.exists(hidden_path):
            try:
                with open(hidden_path, "r") as f:
                    decoded = base64.b64decode(f.read()).decode().split('|')
                    trial_start_ts = float(decoded[0])
                    last_run_ts = float(decoded[1])
            except: pass

        # 3. Lógica de Marcado inicial
        now_ts = datetime.datetime.now().timestamp()
        
        if trial_start_ts is None:
            # PRIMERA VEZ: Marcar todo
            trial_start_ts = now_ts
            last_run_ts = now_ts
            self._save_persistence(trial_start_ts, last_run_ts, reg_path, hidden_path)
            self.is_locked = False
        else:
            # 4. TRAMPA DEL RELOJ (Anti-Time Travel)
            # Margen de 25 horas para evitar falsos positivos por cambios de zona horaria o de horario de verano
            if now_ts < last_run_ts - 90000: 
                self.is_locked = True
                print("🚨 FRAUDE DETECTADO: EL RELOJ FUE ATRASADO MÁS DE UN DÍA.")
                return
            elif now_ts < last_run_ts:
                # El reloj retrocedió ligeramente (zona horaria). Ajustamos el margen sin bloquear.
                print("⚠️ RELOJ ATRASADO LIGERAMENTE (Posible zona horaria). Ajustando sincronía.")
                last_run_ts = now_ts

            # 5. Verificar expiración real
            start_date = datetime.datetime.fromtimestamp(trial_start_ts)
            days_passed = (datetime.datetime.now() - start_date).days
            
            if days_passed >= 3:
                self.is_locked = True
                print("TRIAL EXPIRADO.")
            else:
                self.is_locked = False
                # Actualizar 'Last Run' para la próxima vez
                self._save_persistence(trial_start_ts, now_ts, reg_path, hidden_path)
                if not self.is_premium:
                    print(f"TRIAL: {3 - days_passed} dias.")
                else:
                    print("WOLF PREMIUM: ACCESO TOTAL.")

    def _save_persistence(self, start, last, reg_path, hidden_path):
        """Centraliza el guardado ofuscado en todas las fuentes."""
        data_str = f"{start}|{last}"
        encoded = base64.b64encode(data_str.encode()).decode()
        
        # Guardar en Registro
        try:
            reg_key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, reg_path)
            winreg.SetValueEx(reg_key, "ConfigData", 0, winreg.REG_SZ, encoded)
            winreg.CloseKey(reg_key)
        except: pass
        
        # Guardar en AppData
        try:
            with open(hidden_path, "w") as f:
                f.write(encoded)
        except: pass
        
        # Guardar en log local (Legacy)
        try:
            with open(trial_log_path, "w") as f:
                f.write(encoded)
        except: pass

    def get_license_info(self):
        """Envía el ID de Hardware e IP para el proceso de compra."""
        try:
            ip = socket.gethostbyname(socket.gethostname())
        except:
            ip = "DESCONOCIDA"
        
        return {
            "hwid": self.hwid,
            "ip": ip,
            "status": "EXPIRADO" if self.is_locked else "ACTIVO"
        }

    def _status(self, msg):
        if self._window: self._window.evaluate_js(f"updateStatus('{msg.upper()}')")

    def cloud_sync_loop(self):
        """Bucle eterno: Revisa si la nube dice que este HWID pagó."""
        # CONFIGURACIÓN: Aquí pondrás tu URL de Firebase (Gratuita)
        while not self.is_premium:
            if self.verify_cloud_status():
                return
            import time
            time.sleep(30) # Revisa cada 30 segundos

    def process_direct_payment(self, card_data=None):
        """Abre tu pasarela de cobro de Stripe vinculada a la PC."""
        self._status("CONECTANDO CON PASARELA BANCARIA...")
        
        # LINK DE PAGO CORRECTO EN VIVO
        STRIPE_PAYMENT_LINK = "https://buy.stripe.com/eVq6oAaOfg837Ih5cT6J200"
        
        # Inyectamos el ID de Hardware al link (Truco para auto-activación)
        final_url = f"{STRIPE_PAYMENT_LINK}?client_reference_id={self.hwid}"
        webbrowser.open(final_url)
        
        self._status("ESPERANDO VALIDACIÓN DE PAGO... ⏳")
        print(f"📡 WOLF SYNC: Link abierto para HWID: {self.hwid}")
        print(f"🔗 URL FINAL: {final_url}")

    def activate_premium_remotely(self):
        """Desbloqueo total instantáneo sin intervención de Nat."""
        # Se remueve la definición local de key_path por usar la global.
        key = hashlib.sha256((self.hwid + SALT).encode()).hexdigest()
        
        try:
            with open(key_path, "w") as f: f.write(key)
            self.is_locked = False
            self.is_premium = True
            if self._window: 
                self._window.evaluate_js("closePremiumVault()")
                self._window.evaluate_js("updateIntel('WOLF PREMIUM ACTIVADO')")
                self._window.evaluate_js("document.getElementById('premiumBtn').innerText = 'WOLF PREMIUM: ACTIVO ✅'")
                self._window.evaluate_js("document.getElementById('premiumBtn').style.borderColor = '#0df259'")
                self._window.evaluate_js("document.getElementById('premiumBtn').style.color = '#0df259'")
            self._status("¡COMPRA EXITOSA! ACCESO TOTAL.")
        except: pass

if __name__ == "__main__":
    html_file = os.path.join(html_dir, "WOLF_VISION_DESIGN_PRO.html")
    api = MediaInterfaceApi()
    
    window = webview.create_window(
        'WOLF VISION PRO - NEON INTERFACE', 
        html=open(html_file, "r", encoding="utf-8").read(), 
        js_api=api,
        width=1250, height=850
    )
    
    api.set_window(window)
    
    from webview.dom import DOMEventHandler
    
    def on_drag(e):
        pass

    def on_drop(e):
        try:
            files = e.get('dataTransfer', {}).get('files', [])
            if len(files) > 0:
                file = files[0]
                # Pywebview inyecta 'pywebviewFullPath' en WebView2
                path = file.get('pywebviewFullPath') or file.get('name')
                print(f"📡 WOLF VISIÓN CAPTURA DROP: {path}")
                threading.Thread(target=lambda: api.drop_file(path)).start()
                try:
                    js_code = f"lastPath = '{path.replace(chr(92), chr(92)*2)}';"
                    window.evaluate_js(js_code)
                except:
                    pass
        except Exception as ex:
            print("Error capturando drop:", ex)

    def bind_window(win):
        # Escuchadores del DOM en Python para capturar la ruta absoluta
        win.dom.document.events.dragenter += DOMEventHandler(on_drag, True, True)
        win.dom.document.events.dragover += DOMEventHandler(on_drag, True, True, debounce=200)
        win.dom.document.events.drop += DOMEventHandler(on_drop, True, True)
    
    # Lanzamos el chequeo de motor en un hilo para que no bloquee la interfaz
    threading.Thread(target=api.check_engine_setup, daemon=True).start()
    
    webview.start(bind_window, window)
