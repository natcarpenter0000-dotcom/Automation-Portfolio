import os
import configparser

local_app_data = os.environ.get('LOCALAPPDATA')
config_dir = os.path.join(local_app_data, 'SparkingZERO', 'Saved', 'Config', 'Windows')
engine_ini_path = os.path.join(config_dir, 'Engine.ini')
game_settings_path = os.path.join(config_dir, 'GameUserSettings.ini')

# Tweaks for Engine.ini
engine_tweaks = """
[SystemSettings]
r.SceneColorFringeQuality=0
r.MaxAnisotropy=0
r.vt.maxanisotropy=0
r.LODDistanceScale=0.5
r.BloomQuality=0
r.MotionBlurQuality=0
r.DepthOfFieldQuality=0
r.VignetteGb=0
r.Color.Mid=0.4
r.DynamicRes.MaxUpscaleScore=100
r.Upscale.Quality=0
r.ShadowQuality=0
r.AmbientOcclusionLevels=0
r.SSR.Quality=0
r.DetailMode=0
r.LightFunctionQuality=0
r.LightShaftQuality=0
r.StaticMeshLODDistanceScale=0.5
r.PostProcessAAQuality=0
r.Shaders.Optimize=1
r.ViewDistanceScale=0.6
"""

def update_engine_ini():
    with open(engine_ini_path, 'a') as f:
        f.write("\n" + engine_tweaks)
    print("Engine.ini updated.")

def update_game_settings():
    content = ""
    with open(game_settings_path, 'r') as f:
        content = f.read()
    
    # Simple replacement for resolution and options
    replacements = {
        'Option_ResolutionX=1600': 'Option_ResolutionX=1280',
        'Option_ResolutionY=900': 'Option_ResolutionY=720',
        'ResolutionSizeX=1600': 'ResolutionSizeX=1280',
        'ResolutionSizeY=900': 'ResolutionSizeY=720',
        'DesiredScreenWidth=1600': 'DesiredScreenWidth=1280',
        'DesiredScreenHeight=900': 'DesiredScreenHeight=720',
        'Option_ShadowQuality=1': 'Option_ShadowQuality=0',
        'Option_AntiAliasingQuality=1': 'Option_AntiAliasingQuality=0',
        'Option_FoliageQuality=1': 'Option_FoliageQuality=0',
        'Option_Vsync=True': 'Option_Vsync=False' # Ensure it's off
    }
    
    for old, new in replacements.items():
        content = content.replace(old, new)
        
    # Also handle the vs variables
    content = content.replace('Option_ShadowQualityVs=2', 'Option_ShadowQualityVs=0')
    content = content.replace('Option_AntiAliasingQualityVs=2', 'Option_AntiAliasingQualityVs=0')
    
    with open(game_settings_path, 'w') as f:
        f.write(content)
    print("GameUserSettings.ini updated.")

if __name__ == "__main__":
    update_engine_ini()
    update_game_settings()
