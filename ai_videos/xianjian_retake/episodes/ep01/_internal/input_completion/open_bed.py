"""兼容原机位入口，始终从剧库解析最新实例。"""
import sys
from pathlib import Path
root = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(root))
from tools.open_environment import open_on_camera
args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
card, _, view = (args[0] if args else "bed").partition("_")
open_on_camera(root, "xianjian_retake", "yuhang", card, view or "front", args[1] if len(args)>1 else "closed")
