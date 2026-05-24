# Pronunciation Clip Cutter

Sistema para cortar frases de videos de YouTube y usarlas para practicar pronunciación con chorusing.

## Archivos

- `main.py`
- `clips.txt`
- `download.bat`
- `prompt.txt`
- `yt-dlp.exe`

También necesitas tener `ffmpeg` instalado.

## prompt.txt

Tiene el prompt para usar en ChatGPT.

Flujo:

1. Pegar el prompt en ChatGPT.
2. Pasar link + transcript del video.
3. ChatGPT propone frases buenas.
4. Revisar si el audio está limpio.
5. ChatGPT genera las líneas para `clips.txt`.

## clips.txt

Formato:

`video|youtube_id|url|titulo_opcional`

`clip|youtube_id|inicio|fin|archivo_salida|texto`

Ejemplo:

`video|S3u7gQhrWZo|https://youtu.be/S3u7gQhrWZo|Pokemon Emerald`

`clip|S3u7gQhrWZo|00:00:23.0|00:00:30.0|01_phrase_RAW.mp3|I've been thinking a lot about this one.`

## Uso

Ejecutar:

`python .\main.py`

El script:

1. Lee `clips.txt`.
2. Descarga el audio si hace falta.
3. Corta los clips.
4. Añade 1 segundo extra antes y después.
5. Guarda todo en `clips_raw/`.
6. Borra el audio completo después de cortar.

## Práctica

Por clip:

1. Escuchar 10 veces.
2. Murmurar encima 5 veces.
3. Hacer chorusing 20-30 veces.
4. Bajar volumen y repetir 10 veces.
5. Decirlo solo 3 veces.

Mejor pocas frases excelentes que muchas frases mediocres.
