import subprocess
from pathlib import Path
from collections import defaultdict

CONFIG_FILE = Path("clips.txt")
OUT_DIR = Path("clips_raw")
DOWNLOAD_BAT = Path("download.bat")

DELETE_DOWNLOADED_AUDIO = True
SKIP_EXISTING_CLIPS = False
PADDING_SECONDS = 1.0

OUT_DIR.mkdir(exist_ok=True)


def run(command: list[str]) -> None:
    subprocess.run(command, check=True)


def timestamp_to_seconds(timestamp: str) -> float:
    parts = timestamp.strip().split(":")

    if len(parts) == 3:
        hours = int(parts[0])
        minutes = int(parts[1])
        seconds = float(parts[2])
        return hours * 3600 + minutes * 60 + seconds

    if len(parts) == 2:
        minutes = int(parts[0])
        seconds = float(parts[1])
        return minutes * 60 + seconds

    raise ValueError(f"Timestamp inválido: {timestamp}")


def seconds_to_timestamp(total_seconds: float) -> str:
    total_seconds = max(0, total_seconds)

    hours = int(total_seconds // 3600)
    remaining = total_seconds % 3600
    minutes = int(remaining // 60)
    seconds = remaining % 60

    return f"{hours:02d}:{minutes:02d}:{seconds:04.1f}"


def add_padding(start: str, end: str) -> tuple[str, str]:
    start_seconds = timestamp_to_seconds(start)
    end_seconds = timestamp_to_seconds(end)

    padded_start = seconds_to_timestamp(start_seconds - PADDING_SECONDS)
    padded_end = seconds_to_timestamp(end_seconds + PADDING_SECONDS)

    return padded_start, padded_end


def parse_config(config_path: Path):
    if not config_path.exists():
        raise FileNotFoundError(f"No encontré {config_path}")

    videos = {}
    clips = []

    with config_path.open("r", encoding="utf-8-sig") as file:
        for line_number, raw_line in enumerate(file, start=1):
            line = raw_line.strip()

            if not line or line.startswith("#"):
                continue

            parts = line.split("|")
            kind = parts[0].strip().lower()

            if kind == "video":
                # Formato:
                # video|youtube_id|url|titulo_opcional
                if len(parts) not in (3, 4):
                    raise ValueError(
                        f"Error en línea {line_number}: formato video inválido.\n"
                        f"Usa: video|youtube_id|url|titulo_opcional"
                    )

                youtube_id = parts[1].strip()
                url = parts[2].strip()
                title = parts[3].strip() if len(parts) == 4 else ""

                if not youtube_id:
                    raise ValueError(f"Error en línea {line_number}: youtube_id vacío.")

                if not url:
                    raise ValueError(f"Error en línea {line_number}: URL vacía.")

                videos[youtube_id] = {
                    "url": url,
                    "title": title,
                    "audio_file": f"{youtube_id}.mp3",
                }

            elif kind == "clip":
                # Formato:
                # clip|youtube_id|inicio|fin|nombre_salida|texto
                if len(parts) != 6:
                    raise ValueError(
                        f"Error en línea {line_number}: formato clip inválido.\n"
                        f"Usa: clip|youtube_id|inicio|fin|nombre_salida|texto"
                    )

                youtube_id = parts[1].strip()
                start = parts[2].strip()
                end = parts[3].strip()
                name = parts[4].strip()
                text = parts[5].strip()

                if not youtube_id:
                    raise ValueError(f"Error en línea {line_number}: youtube_id vacío.")

                if not start or not end:
                    raise ValueError(f"Error en línea {line_number}: tiempo inicio/fin vacío.")

                if not name:
                    raise ValueError(f"Error en línea {line_number}: nombre_salida vacío.")

                clips.append(
                    {
                        "youtube_id": youtube_id,
                        "start": start,
                        "end": end,
                        "name": name,
                        "text": text,
                        "line": line_number,
                    }
                )

            else:
                raise ValueError(
                    f"Error en línea {line_number}: tipo desconocido '{parts[0]}'. "
                    f"Usa 'video' o 'clip'."
                )

    return videos, clips


def ensure_audio(youtube_id: str, videos: dict) -> bool:
    """
    Returns True if this script downloaded the audio.
    Returns False if the audio already existed.
    """
    if youtube_id not in videos:
        raise FileNotFoundError(
            f"No hay línea video registrada para el ID: {youtube_id}"
        )

    audio_file = videos[youtube_id]["audio_file"]
    audio_path = Path(audio_file)

    if audio_path.exists():
        print(f"OK: {audio_file} ya existe. No lo borraré al final.")
        return False

    if not DOWNLOAD_BAT.exists():
        raise FileNotFoundError(
            f"No encontré {DOWNLOAD_BAT}. Necesitas tener download.bat en esta carpeta."
        )

    url = videos[youtube_id]["url"]
    output_base = youtube_id

    print(f"\nNo encontré {audio_file}. Descargando...")
    print(f"URL: {url}")

    run(["cmd", "/c", str(DOWNLOAD_BAT), url, output_base])

    if not audio_path.exists():
        raise FileNotFoundError(
            f"Se intentó descargar {audio_file}, pero no apareció el archivo."
        )

    return True


def cut_clip(clip: dict, videos: dict) -> None:
    youtube_id = clip["youtube_id"]

    if youtube_id not in videos:
        raise FileNotFoundError(
            f"El clip de la línea {clip['line']} usa el ID {youtube_id}, "
            f"pero no existe una línea video para ese ID."
        )

    audio_file = videos[youtube_id]["audio_file"]
    output = OUT_DIR / clip["name"]

    if output.exists() and SKIP_EXISTING_CLIPS:
        print(f"Saltando, ya existe: {output}")
        return

    padded_start, padded_end = add_padding(clip["start"], clip["end"])

    command = [
        "ffmpeg",
        "-y",
        "-i", audio_file,
        "-ss", padded_start,
        "-to", padded_end,
        "-q:a", "2",
        str(output),
    ]

    print(f"\nCortando: {clip['name']}")
    print(f"Video ID: {youtube_id}")
    print(f"Audio: {audio_file}")
    print(f"Tiempo original: {clip['start']} -> {clip['end']}")
    print(f"Tiempo con margen: {padded_start} -> {padded_end}")
    print(f"Texto: {clip['text']}")

    run(command)


def delete_audio_if_needed(youtube_id: str, videos: dict, was_downloaded: bool) -> None:
    if not DELETE_DOWNLOADED_AUDIO:
        return

    if not was_downloaded:
        return

    audio_file = videos[youtube_id]["audio_file"]
    audio_path = Path(audio_file)

    if audio_path.exists():
        print(f"\nBorrando audio temporal: {audio_file}")
        audio_path.unlink()


def main() -> None:
    videos, clips = parse_config(CONFIG_FILE)

    if not clips:
        print("No hay clips en clips.txt")
        return

    clips_by_video = defaultdict(list)

    for clip in clips:
        clips_by_video[clip["youtube_id"]].append(clip)

    print(f"Videos registrados: {len(videos)}")
    print(f"Clips registrados: {len(clips)}")
    print(f"Videos usados por clips: {len(clips_by_video)}")
    print(f"Padding automático: {PADDING_SECONDS} segundo(s) antes y después")

    for youtube_id, video_clips in clips_by_video.items():
        print("\n" + "=" * 60)

        title = videos.get(youtube_id, {}).get("title", "")
        print(f"Procesando video ID: {youtube_id}")

        if title:
            print(f"Título: {title}")

        print(f"Clips de este video: {len(video_clips)}")

        was_downloaded = ensure_audio(youtube_id, videos)

        try:
            for clip in video_clips:
                cut_clip(clip, videos)
        finally:
            delete_audio_if_needed(youtube_id, videos, was_downloaded)

    print(f"\nListo. Los clips RAW están en: {OUT_DIR}/")


if __name__ == "__main__":
    main()