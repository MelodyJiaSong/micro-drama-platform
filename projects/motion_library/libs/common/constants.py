from pathlib import Path

DATA_ROOT = Path(r"C:\workspace\motion_library")
ENGINE_ROOT = Path(r"C:\workspace\toyxyz_RGBMocap")
LIBRARY_DIRS = ("sources", "clips", "workspaces", "motions", "previews", "quarantine", "catalog")
CATEGORIES = (
    "stance_footwork", "hand_strike", "leg_strike", "defense", "grapple_fall",
    "reaction", "acrobatic", "weapon", "pair",
)
PILOT_QUOTAS = {
    "hand_strike": 4, "leg_strike": 4, "defense": 3, "stance_footwork": 3,
    "grapple_fall": 3, "acrobatic": 2, "weapon": 3, "pair": 2,
}
MOTION_STATUSES = ("candidate", "raw", "cleaned", "approved", "reference_only", "rejected", "blocked", "failed")
VISUAL_STATUSES = ("pending", "pass", "fail")
MODELS = ("exmr", "flowhmr", "gvhmr", "prompthmr")
