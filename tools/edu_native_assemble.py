"""按 Seedance 原生视频的真实时长合成教学片、字幕与整期预览。"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.edu_native_video import NativeVideoProduction
from tools.edu_video import FPS, SR, SUB_FONT, SUB_FONTS_DIR, chunks, srt_time


class NativeAssembly:
    def __init__(self, production: NativeVideoProduction) -> None:
        self.production = production
        self.episode = production.episode

    @staticmethod
    def duration(task: dict[str, Any]) -> float:
        return float(task['media']['format']['duration'])

    def timeline(self, lang: str, pilot: bool = False) -> dict[str, Any]:
        if lang not in {'zh', 'en'}:
            raise ValueError(lang)
        state = self.production.load(self.production.run_path)
        tasks = {task['key']: task for task in state['tasks'] if task['lang'] == lang}
        segments = {segment.key: segment for segment in self.production.segments() if segment.lang == lang}
        if pilot:
            from tools.edu_native_review import NativeMediaReview
            keys = set(NativeMediaReview(self.episode).lexicon()['pilots'][lang]['keys'])
            if not keys <= set(segments):
                raise ValueError('试片配置不在当前原生清单')
            segments = {key: value for key, value in segments.items() if key in keys}
            tasks = {key: value for key, value in tasks.items() if key in keys}
        expected = set(segments)
        if set(tasks) != expected or any(tasks[key].get('status') != 'completed' for key in expected):
            raise ValueError(f'{lang} 尚有未完成片段，不能合成')
        shots = []
        subtitles = []
        scenes = []
        offset = 0.0
        for scene in self.production.plan['scenes']:
            if not any(task['shot'] in {shot['id'] for shot in scene['shots']} for task in tasks.values()):
                continue
            scenes.append({'id': scene['id'], 'title': scene['location'], 'subtitle': scene['time'], 't': round(offset, 3)})
            for planned in scene['shots']:
                shot_id = planned['id']
                shot_tasks = sorted((task for task in tasks.values() if task['shot'] == shot_id), key=lambda task: task['segment'])
                if not shot_tasks:
                    continue
                shot_offset = offset
                segment_rows = []
                for task in shot_tasks:
                    segment = segments[task['key']]
                    actual = self.duration(task)
                    segment_offset = offset
                    for line in segment.lines:
                        scale = actual / segment.duration
                        start = segment_offset + max(0.0, float(line['start']) - segment.start) * scale
                        end = segment_offset + max(0.0, float(line['end']) - segment.start) * scale
                        subtitles.append({
                            'shot': shot_id, 'speaker': line['speaker'], 'text': line['text'],
                            'start': round(start, 3), 'end': round(min(end, segment_offset + actual - 0.02), 3),
                            'timing_basis': 'prompt_offset_scaled_to_actual_segment_duration',
                        })
                    segment_rows.append({
                        'key': task['key'], 'offset': round(segment_offset, 3), 'duration': round(actual, 3),
                        'requested_duration': segment.duration, 'video': task['video'], 'sha256': task['video_sha256'],
                    })
                    offset += actual
                shots.append({
                    'id': shot_id, 'title': planned['title'], 'scene': scene['id'], 'offset': round(shot_offset, 3),
                    'duration': round(offset - shot_offset, 3), 'visual_route': next(
                        shot['visual_route'] for shot in self.production.manifest['shots'] if shot['id'] == shot_id),
                    'segments': segment_rows,
                })
        return {
            'version': 'native-pilot720p' if pilot else 'native720p', 'lang': lang, 'duration': round(offset, 3),
            'timing_basis': 'actual_decoded_segment_durations; subtitle_offsets_scaled_within_each_segment',
            'remote_asr': 'not_run', 'scenes': scenes, 'shots': shots, 'subtitles': subtitles,
        }

    def write_srt(self, timeline: dict[str, Any], path: Path) -> None:
        rows = []
        number = 0
        for line in timeline['subtitles']:
            parts = chunks(line['text'], timeline['lang'])
            weights = [max(len(part), 1) for part in parts]
            total = sum(weights)
            cursor = line['start']
            for part, weight in zip(parts, weights):
                end = cursor + (line['end'] - line['start']) * weight / total
                number += 1
                rows.append(f'{number}\n{srt_time(cursor)} --> {srt_time(end)}\n{part}\n')
                cursor = end
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('\n'.join(rows), encoding='utf-8')

    def normalized(self, task: dict[str, Any], visual_route: str, destination: Path) -> None:
        source = self.episode / task['video']
        images = []
        if visual_route == 'web':
            board = self.production.load(self.episode / 'storyboard/storyboard.json')
            image_path = next(shot['image']['path'] for scene in board['scenes'] for shot in scene['shots']
                              if shot['id'] == task['shot'])
            images.append(self.episode.parents[2] / image_path)
            if task['shot'] == 'V38':
                images.append(self.episode / 'storyboard/diagrams/V38b.png')
        signature = {'video_sha256': task['video_sha256'],
                     'image_sha256': [hashlib.sha256(image.read_bytes()).hexdigest() for image in images]}
        metadata = destination.with_suffix('.json')
        if destination.is_file() and metadata.is_file() and self.production.load(metadata) == signature:
            return
        destination.parent.mkdir(parents=True, exist_ok=True)
        duration = self.duration(task)
        scale = 'scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2'
        cmd = ['ffmpeg', '-y', '-loglevel', 'error']
        if visual_route == 'web':
            if task['shot'] == 'V38':
                first_duration = min(5.0, duration)
                cmd += ['-loop', '1', '-t', f'{first_duration:.3f}', '-i', str(images[0]),
                        '-loop', '1', '-t', f'{duration - first_duration:.3f}', '-i', str(images[1]), '-i', str(source)]
                cmd += ['-filter_complex',
                        f'[0:v]{scale},fps={FPS}[a];[1:v]{scale},fps={FPS}[b];[a][b]concat=n=2:v=1:a=0[v]',
                        '-map', '[v]', '-map', '2:a:0']
            else:
                cmd += ['-loop', '1', '-i', str(images[0]), '-i', str(source), '-map', '0:v:0', '-map', '1:a:0']
        else:
            cmd += ['-i', str(source), '-map', '0:v:0', '-map', '0:a:0']
        if task['shot'] != 'V38':
            cmd += ['-vf', f'{scale},fps={FPS},format=yuv420p']
        cmd += ['-af', f'aresample={SR},apad', '-t', f'{duration:.3f}', '-c:v', 'libx264', '-crf', '18',
                '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', str(destination)]
        subprocess.run(cmd, check=True)
        self.production.save(metadata, signature)

    def assemble(self, lang: str, pilot: bool = False, output_path: Path | None = None) -> dict[str, Any]:
        from tools.edu_native_review import NativeMediaReview
        review = NativeMediaReview(self.episode)
        review.lexicon()
        signature = self.production.verified_pilot_signature(lang) if pilot else None
        timeline = self.timeline(lang, pilot)
        work = self.episode / 'renders/assembled720p' / (f'pilot_{lang}' if pilot else lang)
        final = self.episode / 'renders/exports' / ('pilot720p' if pilot else 'native720p')
        work.mkdir(parents=True, exist_ok=True)
        final.mkdir(parents=True, exist_ok=True)
        normalized = []
        source_tasks = {task['key']: task for task in self.production.load(self.production.run_path)['tasks']}
        for shot in timeline['shots']:
            for task in shot['segments']:
                source_task = source_tasks[task['key']]
                destination = work / 'segments' / f"{shot['id']}_{source_task['segment']:02d}.mp4"
                self.normalized(source_task, shot['visual_route'], destination)
                normalized.append(destination)
        listing = work / 'concat.txt'
        listing.write_text(''.join(f"file '{path.as_posix()}'\n" for path in normalized), encoding='utf-8')
        joined = work / 'joined.mp4'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(listing),
                        '-c', 'copy', str(joined)], check=True)
        suffix = '.en' if lang == 'en' else ''
        srt = final / f'{self.episode.name}{suffix}.srt'
        self.write_srt(timeline, srt)
        if output_path is not None and pilot:
            raise ValueError('原生试片使用固定输出路径，不能自定义 output_path')
        output = output_path or final / f'{self.episode.name}{suffix}.mp4'
        output = output.resolve()
        if not output.is_relative_to(self.episode) or output.is_relative_to(self.episode / 'final'):
            raise ValueError('候选输出必须位于本期目录且不能覆盖 final 确认版')
        output.parent.mkdir(parents=True, exist_ok=True)
        temporary = output.with_name(f'.{output.stem}.tmp.mp4')
        subtitle_path = srt.as_posix().replace(':', r'\:')
        fonts = SUB_FONTS_DIR.as_posix().replace(':', r'\:')
        from tools.subtitle_style import SubtitleStyle
        font_size = SubtitleStyle().srt_font_size(lang, 1280, 720)
        margin_v = SubtitleStyle().srt_margin_v(1280, 720)
        style = (f'FontName={SUB_FONT},FontSize={font_size},Bold=0,PrimaryColour=&H00FFFFFF,OutlineColour=&H001F1D1D,'
                 f'BorderStyle=1,Outline=1.2,Shadow=0,MarginV={margin_v}')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(joined), '-vf',
                        f"subtitles='{subtitle_path}':fontsdir='{fonts}':force_style='{style}'",
                        '-af', f'loudnorm=I=-16:TP=-1.5:LRA=11,aresample={SR}', '-c:v', 'libx264', '-crf', '18',
                        '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                        '-movflags', '+faststart', str(temporary)], check=True)
        temporary.replace(output)
        decoded = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(output), '-f', 'null', '-'], check=False,
                                 capture_output=True, text=True, encoding='utf-8', errors='replace')
        if decoded.returncode or decoded.stderr.strip():
            raise RuntimeError(f'{lang} 成片完整解码失败：{decoded.stderr[:300]}')
        probe = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,width,height',
                                '-of', 'json', str(output)], capture_output=True, text=True, check=True)
        media = json.loads(probe.stdout)
        if (1280, 720) not in [(stream.get('width'), stream.get('height')) for stream in media['streams']
                               if stream.get('codec_type') == 'video']:
            raise RuntimeError(f'{lang} 成片不是1280x720')
        if not any(stream.get('codec_type') == 'audio' for stream in media['streams']):
            raise RuntimeError(f'{lang} 成片缺少音轨')
        actual = float(media['format']['duration'])
        if abs(actual - timeline['duration']) > 1.0:
            raise RuntimeError(f'{lang} 成片时长{actual:.3f}与分段总计{timeline["duration"]:.3f}不符')
        timeline['final'] = output.relative_to(self.episode).as_posix()
        timeline['final_duration'] = actual
        timeline['final_sha256'] = hashlib.sha256(output.read_bytes()).hexdigest()
        timeline['media'] = media
        timeline_path = self.episode / f'production_timeline{".pilot" if pilot else ""}{suffix}.json'
        self.production.save(timeline_path, timeline)
        preview_path = self.episode / 'previews' / f'{"pilot" if pilot else "native"}_{lang}' / f'preview{suffix}.json'
        self.preview(lang, timeline, timeline_path, srt, preview_path)
        package = review.lexicon()['pilots'][lang]['review'] if pilot else f'reviews/native_media/{lang}-{timeline["final_sha256"][:12]}'
        timeline['native_media_review'] = {'package': package, 'status': 'awaiting_actual_audio_and_visual_review'}
        self.production.save(timeline_path, timeline)
        if not (review.path(package) / 'package.json').exists():
            review.prepare(timeline['final'], timeline_path.relative_to(self.episode).as_posix(), lang, package, [],
                           pilot_signature=signature,
                           pilot_keys=review.lexicon()['pilots'][lang]['keys'] if pilot else None)
        else:
            review.current(review.path(package))
        print(json.dumps({'lang': lang, 'video': timeline['final'], 'duration': actual,
                          'preview': preview_path.relative_to(self.episode).as_posix()}, ensure_ascii=False), flush=True)
        return timeline

    def preview(self, lang: str, timeline: dict[str, Any], timeline_path: Path, srt: Path, preview_path: Path | None = None) -> None:
        suffix = '.en' if lang == 'en' else ''
        thumbs = preview_path.parent / 'thumbs' if preview_path else self.episode / 'renders/assembled720p' / lang / 'thumbs'
        thumbs.mkdir(parents=True, exist_ok=True)
        video = self.episode / timeline['final']
        items = []
        for shot in timeline['shots']:
            thumb = thumbs / f"{shot['id']}.jpg"
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f"{shot['offset'] + 0.5:.3f}", '-i', str(video),
                            '-frames:v', '1', '-vf', 'scale=480:-1', '-q:v', '5', str(thumb)], check=True)
            lines = [line for line in timeline['subtitles'] if line['shot'] == shot['id']]
            items.append({
                't': shot['offset'], 'end': round(shot['offset'] + shot['duration'], 3),
                'title': f"{shot['id']} · {shot['title']}",
                'subtitle': ' / '.join(f"{line['speaker']}：{line['text']}" for line in lines),
                'badge': f"{shot['duration']:.1f}s", 'chapter': shot['scene'],
                'image': thumb.relative_to(self.episode.parents[2]).as_posix(),
            })
        board = self.production.load(self.episode / 'storyboard/storyboard.json')
        root = self.episode.parents[2]
        repaired = bool(timeline.get('audio_repair'))
        data = {
            'title': board['title'],
            'tagline': '即梦克隆音色 · 统一参考声样 · 720p' if repaired else 'Seedance 原生配音 · 720p · 实际生成音轨',
            'lang': lang, 'video': video.relative_to(root).as_posix(), 'duration': timeline['final_duration'],
            'chapters': timeline['scenes'], 'items': items,
            'languages': [
                {'lang': code, 'label': '中文' if code == 'zh' else 'English',
                 'preview': (self.episode / f"preview{'.en' if code == 'en' else ''}.json").relative_to(root).as_posix()}
                for code in ('zh', 'en')],
            'links': [
                {'label': '实际分段时间轴', 'path': timeline_path.relative_to(root).as_posix()},
                {'label': '字幕', 'path': srt.relative_to(root).as_posix()},
                {'label': '讲稿', 'path': (self.episode / f"script{suffix}.md").relative_to(root).as_posix()},
                {'label': '制作任务与审计索引', 'path': (self.episode / 'production_run.json').relative_to(root).as_posix()},
            ],
            'timing_note': ('镜头按真实视频时长拼接；字幕按媒体服务实际配音时长重排；远程ASR在最终编码后另行检查。' if repaired else
                            '镜头按真实视频时长拼接；字幕起点按分段内提示词时间缩放；远程ASR在最终编码后另行检查。'),
            'notes': ([{
                'title': '音轨修复说明',
                'items': [
                    '未调用视频生成；使用原无字幕母版本地重烧字幕，整片统一为即梦SeedAudio克隆参考音轨。',
                    '林、阿凯分别使用同一组主角参考声样生成的长期音色ID；字幕按实际配音时长重排，不截断台词，个别超长句做轻度语速适配。',
                    '远程ASR与修复后音轨独立听审未完成，请实际播放检查。',
                ],
            }] if repaired else [{
                'title': '音轨与字幕',
                'items': [
                    '本片使用Seedance随视频生成的原生音轨，未使用preview TTS。',
                    '镜头按真实视频时长拼接；字幕起点按分段内提示词时间缩放。',
                    '远程ASR与生成后音轨独立听审未完成，请实际播放听审。',
                ],
            }]),
        }
        destination = preview_path or self.episode / f'preview{suffix}.json'
        if preview_path:
            data['languages'] = []
            data['title'] += ' · 原生试片' if timeline['version'] == 'native-pilot720p' else ' · 待审候选'
        self.production.save(destination, data)
        query = f'&lang={lang}' if lang == 'en' else ''
        print(f"/episode-preview?path={destination.parent.relative_to(root).as_posix()}{query}", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('episode', type=Path)
    parser.add_argument('languages', nargs='*', choices=['zh', 'en'], default=['zh', 'en'])
    parser.add_argument('--pilot', action='store_true', help='仅合成配置的代表原生片段，不要求整期完成')
    parser.add_argument('--output', type=Path, help='本期目录内的版本化候选输出，避免覆盖正在播放的旧文件')
    args = parser.parse_args()
    production = NativeVideoProduction(args.episode)
    assembly = NativeAssembly(production)
    output = (production.episode / args.output).resolve() if args.output else None
    for lang in dict.fromkeys(args.languages):
        assembly.assemble(lang, args.pilot, output)
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    raise SystemExit(main())
