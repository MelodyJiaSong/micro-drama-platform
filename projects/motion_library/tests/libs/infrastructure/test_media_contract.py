from pathlib import Path

from libs.infrastructure.clients.media__client import MediaClient


def test_cut_command_uses_start_and_exact_duration_as_separate_arguments(tmp_path, monkeypatch):
    commands = []
    monkeypatch.setattr(MediaClient, "_tool", staticmethod(lambda name: f"C:/tools/{name}.exe"))
    monkeypatch.setattr("libs.infrastructure.clients.media__client.subprocess.run", lambda command, check: commands.append((command, check)))
    output = tmp_path / "clips" / "clip 中文 & (1)" / "clip.mp4"

    MediaClient().cut(Path("source 中文.mp4"), output, 1.25, 3.75)

    command, check = commands[0]
    assert check is True
    assert command[command.index("-ss") + 1] == "1.250000"
    assert command[command.index("-t") + 1] == "2.500000"
    assert command[command.index("-i") + 1] == "source 中文.mp4"
    assert command[-1] == str(output)


def test_probe_uses_video_stream_duration_when_container_is_longer(tmp_path, monkeypatch):
    class Result:
        stdout = b'{"streams":[{"codec_type":"video","codec_name":"h264","width":720,"height":480,"avg_frame_rate":"30000/1001","duration":"112.2121"}],"format":{"format_name":"ogg","duration":"177.763"}}'

    monkeypatch.setattr(MediaClient, "_tool", staticmethod(lambda name: name))
    monkeypatch.setattr("libs.infrastructure.clients.media__client.subprocess.run", lambda *args, **kwargs: Result())

    technical = MediaClient().probe(tmp_path / "source.ogv", tmp_path / "probe.json")

    assert technical["duration"] == 112.2121
    assert technical["width"] == 720


def test_contact_sheet_seeks_timestamps_instead_of_decoding_full_movie(tmp_path, monkeypatch):
    commands = []
    monkeypatch.setattr(MediaClient, "_tool", staticmethod(lambda name: name))
    monkeypatch.setattr("libs.infrastructure.clients.media__client.subprocess.run", lambda command, check: commands.append(command))

    times = MediaClient().contact_sheet(tmp_path / "movie.mp4", tmp_path / "sheet.jpg", 120.0)

    assert len(commands) == len(times) + 1
    assert commands[0][commands[0].index("-ss") + 1] == "5.000000"
    assert commands[0].index("-ss") < commands[0].index("-i")
    assert "tile=4x3" in commands[-1]


def test_review_sheets_use_timestamp_seeks_for_long_sources(tmp_path, monkeypatch):
    commands = []
    class Result:
        stdout = b'{"streams":[{"codec_type":"video","duration":"12.0"}],"format":{"duration":"99.0"}}'
    def run(command, check, capture_output=False):
        if command[0] == "ffprobe":
            return Result()
        commands.append(command)
    monkeypatch.setattr(MediaClient, "_tool", staticmethod(lambda name: name))
    monkeypatch.setattr("libs.infrastructure.clients.media__client.subprocess.run", run)

    MediaClient().review_sheets(tmp_path / "movie.mp4", tmp_path / "reviews", 1.0)

    assert len(commands) == 13
    assert commands[0][commands[0].index("-ss") + 1] == "0.000000"
    assert commands[-2][commands[-2].index("-ss") + 1] == "11.000000"
    assert "tile=4x3" in commands[-1]
