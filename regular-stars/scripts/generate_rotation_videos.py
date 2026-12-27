"""Render 15-second videos for the stored 3- through 8-ray motions.

The program reads the compact geometry embedded in the repository's standalone
path player, so the videos use exactly the same centre paths, orientation
schedules, swept outlines, and reported areas as the interactive display.
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_REPO = SCRIPT_DIR.parents[1]
DEFAULT_OUTPUT = SCRIPT_DIR.parent / "video-output"

BACKGROUND = "#f7f9fc"
SWEEP_FILL = "#c8e1ff"
SWEEP_EDGE = "#247bd1"
STAR = "#e36a16"
TRACE = "#2e9b57"
TRAIL = "#526273"
TEXT = "#182230"


@dataclass(frozen=True)
class MotionState:
    centre: complex
    angle: float
    local: float


@dataclass(frozen=True)
class Projection:
    width: int
    height: int
    world_centre: complex
    scale: float

    def __call__(self, point: complex) -> tuple[int, int]:
        return (
            round(self.width / 2 + (point.real - self.world_centre.real) * self.scale),
            round(self.height / 2 - (point.imag - self.world_centre.imag) * self.scale),
        )


def scaled_projection(project: Projection, factor: int) -> Projection:
    return Projection(
        project.width * factor,
        project.height * factor,
        project.world_centre,
        project.scale * factor,
    )


def display_width(base_width: float, project: Projection, supersample: int = 1) -> int:
    """Scale a 1920-wide design measurement to the current render surface."""
    return max(1, round(base_width * project.width / 1920 * supersample))


def player_geometry(repo: Path) -> dict[str, dict]:
    """Use the same decoder, orientation and tip samples as the offline JS model."""
    directory = repo / "regular-stars"
    script = directory / "research" / "sample.mjs"
    player = directory / "rotation-player.html"
    result = subprocess.check_output(["node", script, "--geometry", "--player", player])
    data = json.loads(result)
    cross = data["4"]
    cross["samples"] = {}
    cross["sampler"] = ["node", str(script), "4", "--batch", "--player", str(player)]
    return data


def parse_player_data(repo: Path) -> dict[str, dict]:
    data = player_geometry(repo)
    return {str(i): data[str(i)] for i in range(3, 9)}


def sample_cross(dataset: dict, positions) -> None:
    needed = sorted(set(positions) - dataset["samples"].keys())
    if not needed:
        return
    raw = subprocess.check_output(dataset["sampler"], input=json.dumps(needed).encode())
    for u, (x, y, t) in zip(needed, json.loads(raw), strict=True):
        dataset["samples"][u] = MotionState(complex(x, y), t, u)


def rotate(point: complex, angle: float) -> complex:
    return point * complex(math.cos(angle), math.sin(angle))


def loop_motion(dataset: dict, position: float) -> MotionState:
    n = int(dataset["n"])
    if "sampler" in dataset:
        sample_cross(dataset, [position])
        return dataset["samples"][position]
    symmetry = int(dataset["symmetry"])
    base = [complex(*point) for point in dataset["base"]]
    fractions = dataset["fractions"]
    if position >= 1:
        return MotionState(base[0], 2 * math.pi / n, 1.0)

    position = max(0.0, position)
    sector_position = position * symmetry
    sector = min(symmetry - 1, math.floor(sector_position))
    within_sector = sector_position - sector
    segment_position = within_sector * len(base)
    segment = min(len(base) - 1, math.floor(segment_position))
    alpha = segment_position - segment
    sector_angle = -2 * math.pi * sector / symmetry
    start = rotate(base[segment], sector_angle)
    if segment + 1 < len(base):
        finish = rotate(base[segment + 1], sector_angle)
    else:
        finish = rotate(base[0], sector_angle - 2 * math.pi / symmetry)
    centre = start + alpha * (finish - start)
    local_fraction = fractions[segment] + alpha * (fractions[segment + 1] - fractions[segment])
    delta = 2 * math.pi / (n * symmetry)
    return MotionState(centre, (sector + local_fraction) * delta, position)


def split_loop(n: int, position: float) -> tuple[int, float]:
    if position >= 1:
        phase_repetition, local = n - 1, 1.0
    else:
        total = max(0.0, position) * n
        phase_repetition = math.floor(total)
        local = total - phase_repetition
        if phase_repetition > 0 and local < 1e-10:
            phase_repetition -= 1
            local = 1.0
    return phase_repetition, local


def full_turn_motion(dataset: dict, position: float) -> MotionState:
    n = int(dataset["n"])
    phase_repetition, local = split_loop(n, position)
    state = loop_motion(dataset, local)
    return MotionState(
        state.centre,
        state.angle + phase_repetition * 2 * math.pi / n,
        local,
    )


def motion(dataset: dict, position: float, mode: str) -> MotionState:
    return full_turn_motion(dataset, position) if mode == "full-turn" else loop_motion(dataset, position)


def make_projection(dataset: dict, width: int, height: int, fit: float) -> Projection:
    min_x, min_y, max_x, max_y = map(float, dataset["bounds"])
    world_width = max_x - min_x
    world_height = max_y - min_y
    scale = min(width * fit / world_width, height * fit / world_height)
    return Projection(width, height, complex((min_x + max_x) / 2, (min_y + max_y) / 2), scale)


def sample_centre_loop(dataset: dict) -> list[complex]:
    if dataset["midline"]:
        # Macro reference path only. Repeated slides are visible in the body itself.
        return [complex(*p) for p in dataset["midline"]]
    count = len(dataset["base"]) * int(dataset["symmetry"])
    return [loop_motion(dataset, index / count).centre for index in range(count + 1)]


def choose_font(explicit: Path | None, size: int) -> ImageFont.FreeTypeFont:
    candidates = [
        explicit,
        Path(r"C:\Windows\Fonts\msyhbd.ttc"),
        Path(r"C:\Windows\Fonts\msyh.ttc"),
        Path(r"C:\Windows\Fonts\simhei.ttf"),
    ]
    for candidate in candidates:
        if candidate and candidate.is_file():
            return ImageFont.truetype(str(candidate), size=size)
    raise FileNotFoundError("no Chinese-capable font found; pass --font PATH")


def polygon_points(values: list[list[float]], project: Projection) -> list[tuple[int, int]]:
    return [project(complex(x, y)) for x, y in values]


def build_static_frame(
    dataset: dict,
    project: Projection,
    centre_loop: list[complex],
    label_font: ImageFont.FreeTypeFont,
    supersample: int,
) -> Image.Image:
    high_project = scaled_projection(project, supersample)
    frame_high = Image.new("RGB", (high_project.width, high_project.height), BACKGROUND)
    draw = ImageDraw.Draw(frame_high)
    for segment in dataset["hairs"]:
        draw.line(polygon_points(segment, high_project), fill="#c94272",
                  width=display_width(1.5, project, supersample))
    for polygon in dataset["polygons"]:
        outer = polygon_points(polygon["outer"], high_project)
        draw.polygon(outer, fill=SWEEP_FILL)
        for hole_values in polygon["holes"]:
            draw.polygon(polygon_points(hole_values, high_project), fill=BACKGROUND)
        draw.line(
            outer + outer[:1],
            fill=SWEEP_EDGE,
            width=display_width(3, project, supersample),
            joint="curve",
        )
        for hole_values in polygon["holes"]:
            hole = polygon_points(hole_values, high_project)
            draw.line(
                hole + hole[:1],
                fill=SWEEP_EDGE,
                width=display_width(2, project, supersample),
                joint="curve",
            )

    high_loop_pixels = [high_project(point) for point in centre_loop]
    draw.line(
        high_loop_pixels,
        fill=TRAIL,
        width=display_width(2, project, supersample),
        joint="curve",
    )
    frame = frame_high.resize((project.width, project.height), Image.Resampling.LANCZOS)
    draw = ImageDraw.Draw(frame)
    left_label = f'{dataset["n"]}射线\n面积<{dataset["bound"]}'
    margin_x = round(project.width * 70 / 1920)
    margin_y = round(project.width * 52 / 1920)
    spacing = round(project.width * 10 / 1920)
    draw.multiline_text((margin_x, margin_y), left_label, font=label_font, fill=TEXT, spacing=spacing)
    return frame


def traced_loop_points(loop_pixels: list[tuple[int, int]], local: float) -> list[tuple[int, int]]:
    if local <= 0:
        return []
    position = min(1.0, local) * (len(loop_pixels) - 1)
    index = math.floor(position)
    result = loop_pixels[: index + 1]
    if index + 1 < len(loop_pixels):
        alpha = position - index
        x0, y0 = loop_pixels[index]
        x1, y1 = loop_pixels[index + 1]
        result = result + [(round(x0 + alpha * (x1 - x0)), round(y0 + alpha * (y1 - y0)))]
    return result


def render_frame(
    static_frame: Image.Image,
    dataset: dict,
    project: Projection,
    centre_loop: list[complex],
    angle_font: ImageFont.FreeTypeFont,
    position: float,
    mode: str,
    supersample: int,
) -> Image.Image:
    frame = static_frame.copy()
    state = motion(dataset, position, mode)

    min_x, min_y, max_x, max_y = map(float, dataset["bounds"])
    corners = [
        project(complex(x, y))
        for x, y in ((min_x, min_y), (min_x, max_y), (max_x, min_y), (max_x, max_y))
    ]
    margin = display_width(24, project)
    left = max(0, min(x for x, _ in corners) - margin)
    top = max(0, min(y for _, y in corners) - margin)
    right = min(project.width, max(x for x, _ in corners) + margin + 1)
    bottom = min(project.height, max(y for _, y in corners) + margin + 1)

    high_project = scaled_projection(project, supersample)

    def local_high(point: complex) -> tuple[int, int]:
        x, y = high_project(point)
        return x - left * supersample, y - top * supersample

    overlay = Image.new(
        "RGBA",
        ((right - left) * supersample, (bottom - top) * supersample),
        (0, 0, 0, 0),
    )
    draw = ImageDraw.Draw(overlay)
    high_loop_pixels = [local_high(point) for point in centre_loop]
    trace = traced_loop_points(high_loop_pixels, state.local)
    if len(trace) >= 2:
        draw.line(
            trace,
            fill=TRACE,
            width=display_width(3.5, project, supersample),
            joint="curve",
        )

    n = int(dataset["n"])
    centre = local_high(state.centre)
    endpoints: list[tuple[int, int]] = []
    for ray in range(n):
        theta = state.angle + 2 * math.pi * ray / n
        endpoint_world = state.centre + complex(math.cos(theta), math.sin(theta))
        endpoints.append(local_high(endpoint_world))

    ray_width = display_width(9, project, supersample)
    for endpoint in endpoints:
        draw.line([centre, endpoint], fill=STAR, width=ray_width)

    centre_radius = display_width(9, project, supersample)
    draw.ellipse(
        [centre[0] - centre_radius, centre[1] - centre_radius, centre[0] + centre_radius, centre[1] + centre_radius],
        fill=STAR,
    )

    overlay = overlay.resize((right - left, bottom - top), Image.Resampling.LANCZOS)
    frame.paste(overlay, (left, top), overlay)
    draw = ImageDraw.Draw(frame)

    angle = state.angle * 180 / math.pi
    if abs(angle) < 0.5e-7:
        angle = 0.0
    angle_label = f"角度={angle:.7f}°"
    box = draw.textbbox((0, 0), angle_label, font=angle_font)
    label_width = box[2] - box[0]
    margin_x = round(project.width * 70 / 1920)
    margin_y = round(project.width * 52 / 1920)
    draw.text((project.width - margin_x - label_width, margin_y), angle_label, font=angle_font, fill=TEXT)
    return frame


def find_ffmpeg(explicit: Path | None) -> Path:
    if explicit:
        if explicit.is_file():
            return explicit.resolve()
        raise FileNotFoundError(explicit)
    system = shutil.which("ffmpeg")
    if system:
        return Path(system)
    dependencies = SCRIPT_DIR / ".deps"
    if dependencies.is_dir():
        sys.path.insert(0, str(dependencies))
    try:
        import imageio_ffmpeg

        return Path(imageio_ffmpeg.get_ffmpeg_exe())
    except ImportError as error:
        raise RuntimeError(
            "ffmpeg was not found; install requirements.txt or pass --ffmpeg PATH"
        ) from error


def encode_video(
    ffmpeg: Path,
    output: Path,
    *,
    dataset: dict,
    static_frame: Image.Image,
    project: Projection,
    centre_loop: list[complex],
    angle_font: ImageFont.FreeTypeFont,
    fps: int,
    pause_seconds: float,
    motion_seconds: float,
    mode: str,
    supersample: int,
    crf: int,
    preset: str,
) -> None:
    total_seconds = 2 * pause_seconds + motion_seconds
    frame_count = round(total_seconds * fps)
    temporary = output.with_name(f"{output.stem}.tmp{output.suffix}")
    temporary.unlink(missing_ok=True)
    command = [
        str(ffmpeg),
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s:v",
        f"{project.width}x{project.height}",
        "-r",
        str(fps),
        "-i",
        "-",
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        preset,
        "-crf",
        str(crf),
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        "-metadata",
        f'title={dataset["n"]}射线低面积{"整周旋转" if mode == "full-turn" else "单周期运动"}',
        str(temporary),
    ]
    def frame_position(index):
        return min(1.0, max(0.0, (index / fps - pause_seconds) / motion_seconds))

    if "sampler" in dataset:
        positions = [frame_position(i) for i in range(frame_count)]
        if mode == "full-turn":
            positions = [split_loop(dataset["n"], p)[1] for p in positions]
        sample_cross(dataset, positions)

    creation_flags = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
    process = subprocess.Popen(
        command,
        stdin=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        creationflags=creation_flags,
    )
    started = time.perf_counter()
    try:
        assert process.stdin is not None
        previous_position: float | None = None
        frame_bytes: bytes | None = None
        for frame_index in range(frame_count):
            position = frame_position(frame_index)
            if previous_position != position:
                frame = render_frame(
                    static_frame,
                    dataset,
                    project,
                    centre_loop,
                    angle_font,
                    position,
                    mode,
                    supersample,
                )
                frame_bytes = frame.tobytes()
                previous_position = position
            assert frame_bytes is not None
            process.stdin.write(frame_bytes)
            if frame_index % (5 * fps) == 0:
                print(f'n={dataset["n"]}: frame {frame_index}/{frame_count}', flush=True)
        process.stdin.close()
        stderr = process.stderr.read().decode("utf-8", errors="replace") if process.stderr else ""
        return_code = process.wait()
    except BaseException:
        process.kill()
        process.wait()
        temporary.unlink(missing_ok=True)
        raise
    if return_code != 0:
        temporary.unlink(missing_ok=True)
        raise RuntimeError(f"ffmpeg failed for n={dataset['n']}: {stderr.strip()}")
    temporary.replace(output)
    elapsed = time.perf_counter() - started
    print(
        json.dumps(
            {
                "output": str(output),
                "n": dataset["n"],
                "seconds": total_seconds,
                "frames": frame_count,
                "fps": fps,
                "resolution": [project.width, project.height],
                "render_seconds": round(elapsed, 3),
            },
            ensure_ascii=False,
        ),
        flush=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=DEFAULT_REPO)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--rays", type=int, nargs="+", choices=range(3, 9), default=range(3, 9))
    parser.add_argument("--height", type=int, default=2160)
    parser.add_argument("--supersample", type=int, default=2, help="geometry antialiasing factor")
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--pause-seconds", type=float, default=2.5)
    parser.add_argument("--motion-seconds", type=float, default=10.0)
    parser.add_argument("--mode", choices=("full-turn", "one-loop"), default="one-loop")
    parser.add_argument("--fit", type=float, default=0.70, help="fraction of the frame used by the swept bounds")
    parser.add_argument("--font", type=Path)
    parser.add_argument("--ffmpeg", type=Path)
    parser.add_argument("--crf", type=int, default=18)
    parser.add_argument("--preset", default="medium")
    parser.add_argument("--preview-only", action="store_true", help="write start/middle/end PNGs instead of videos")
    args = parser.parse_args()

    if args.height <= 0 or args.height % 6:
        raise ValueError("--height must be a positive multiple of 6")
    if not 1 <= args.supersample <= 4:
        raise ValueError("--supersample must be between 1 and 4")
    if args.fps <= 0:
        raise ValueError("--fps must be positive")
    if args.pause_seconds < 0 or args.motion_seconds <= 0:
        raise ValueError("pause must be nonnegative and motion duration must be positive")
    if not 0.3 <= args.fit <= 0.9:
        raise ValueError("--fit must be between 0.3 and 0.9")

    height = args.height
    width = height * 4 // 3
    data = parse_player_data(args.repo.resolve())
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    label_font = choose_font(args.font, round(width * 0.030))
    angle_font = choose_font(args.font, round(width * 0.027))
    ffmpeg = None if args.preview_only else find_ffmpeg(args.ffmpeg)

    for n in args.rays:
        dataset = data[str(n)]
        project = make_projection(dataset, width, height, args.fit)
        centre_loop = sample_centre_loop(dataset)
        static_frame = build_static_frame(dataset, project, centre_loop, label_font, args.supersample)
        if args.preview_only:
            for name, position in (("start", 0.0), ("middle", 0.5), ("end", 1.0)):
                preview = render_frame(
                    static_frame,
                    dataset,
                    project,
                    centre_loop,
                    angle_font,
                    position,
                    args.mode,
                    args.supersample,
                )
                preview.save(output_dir / f"n{n}-{name}.png")
            print(json.dumps({"n": n, "previews": str(output_dir)}, ensure_ascii=False))
            continue

        assert ffmpeg is not None
        encode_video(
            ffmpeg,
            output_dir / f"n{n}-rotation.mp4",
            dataset=dataset,
            static_frame=static_frame,
            project=project,
            centre_loop=centre_loop,
            angle_font=angle_font,
            fps=args.fps,
            pause_seconds=args.pause_seconds,
            motion_seconds=args.motion_seconds,
            mode=args.mode,
            supersample=args.supersample,
            crf=args.crf,
            preset=args.preset,
        )


if __name__ == "__main__":
    main()
