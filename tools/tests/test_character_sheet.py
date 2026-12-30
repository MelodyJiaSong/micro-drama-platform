from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from character_sheet import compose
from PIL import Image


def test_triptych_preserves_pixels_and_direction_with_mixed_sizes(tmp_path: Path) -> None:
    original = []
    for role,size,color in zip(('front','side','back'),((5,9),(7,4),(3,6)),('red','green','blue')):
        im = Image.new('RGB',size,color)
        im.save(tmp_path/f'c1_Test_{role}.png')
        original.append(im)
    row = compose(tmp_path,'c1_Test')
    with Image.open(row['path']) as image:
        assert image.size == (21,9)
        for i,im in enumerate(original):
            x,y = i*7+(7-im.width)//2,(9-im.height)//2
            assert image.crop((x,y,x+im.width,y+im.height)).tobytes() == im.tobytes()
    assert compose(tmp_path,'c1_Test')['status'] == 'current'


def test_numbered_view_cannot_replace_a_missing_registered_direction(tmp_path):
    from tools.gen_char_images import anchor_frame
    card = tmp_path / "c1_demo"
    (card / "views").mkdir(parents=True)
    (card / "views/views2.png").write_bytes(b"history")
    assert anchor_frame(card, "front") == card / "views/c1_demo_front.png"
    assert not anchor_frame(card, "front").exists()
