from pathlib import Path
import bpy
folder=Path(__file__).resolve().parent
def verify_bed():
    window=bpy.context.window_manager.windows[0]
    with bpy.context.temp_override(window=window):
        cam=window.scene.camera
        areas=[a.spaces.active for a in window.screen.areas if a.type=='VIEW_3D']
        (folder/'bed_view_check.txt').write_text(str((bpy.data.filepath,cam.name,[(a.region_3d.view_perspective,a.camera.name if a.camera else None) for a in areas])),encoding='utf8')
        bpy.ops.screen.screenshot(filepath=str(folder/'bed_view_check.png'))
    return None
bpy.app.timers.register(verify_bed,first_interval=2.0)
