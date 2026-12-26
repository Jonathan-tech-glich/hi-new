# Narrar videos con la referencia de voz de full.mp3

Genera narraciones en español con Qwen3-TTS en la CPU del entorno de Codex. El modelo usa un fragmento de la grabación y su transcripción para aproximar la voz. La síntesis se ejecuta localmente, sin cuenta, clave ni llamadas a ElevenLabs.

## Preparar otro proyecto de Codex

Abre la terminal de un entorno Linux de Codex con Git, Python 3 con pip, FFmpeg, curl, GCC, G++ y Make. Para la instalación inicial, el entorno necesita acceso a GitHub, a sus archivos de descarga y a PyPI si instala CMake. La descarga de los dos modelos ocupa aproximadamente 884 MB. En una terminal del proyecto, ejecuta:

```bash
git clone https://github.com/Jonathan-tech-glich/hi-new.git narrador-voz
cd narrador-voz
```

Ejecuta este bloque desde la carpeta `narrador-voz`. Compila el motor en CPU, verifica los modelos descargados y extrae la referencia del ZIP.

```bash
(
  set -euo pipefail
  destino="$PWD"
  trabajo=$(mktemp -d)
  trap 'rm -rf -- "$trabajo"' EXIT
  mkdir -p "$destino/.runtime" "$destino/.modelos"

  if command -v cmake >/dev/null 2>&1; then
    cmake_cmd=$(command -v cmake)
  else
    python3 -m pip install --only-binary=:all: --target "$trabajo/herramientas" cmake==4.5.1
    cmake_cmd="$trabajo/herramientas/cmake/data/bin/cmake"
  fi

  git init -q "$trabajo/qwentts"
  git -C "$trabajo/qwentts" remote add origin https://github.com/ServeurpersoCom/qwentts.cpp.git
  git -C "$trabajo/qwentts" fetch --depth 1 origin f7e9ad57e01b2fb6a3f55785d683e09a19cc0153
  git -C "$trabajo/qwentts" checkout --detach FETCH_HEAD
  git -C "$trabajo/qwentts" submodule update --init --depth 1
  "$cmake_cmd" -S "$trabajo/qwentts" -B "$trabajo/build" \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_C_COMPILER=gcc -DCMAKE_CXX_COMPILER=g++ \
    -DGGML_BLAS=OFF
  "$cmake_cmd" --build "$trabajo/build" --target qwen-tts -j 4
  cp -a "$trabajo/build/qwen-tts" "$trabajo/build/"libggml*.so* "$destino/.runtime/"
  cp "$trabajo/qwentts/LICENSE" "$destino/.runtime/LICENSE-qwentts"
  cp "$trabajo/qwentts/ggml/LICENSE" "$destino/.runtime/LICENSE-ggml"

  modelos=https://github.com/bear1643/qwen3-tts-gguf-mirror/releases/download/v0.6b-mirror
  for archivo in qwen-talker-0.6b-base-Q4_K_M.gguf qwen-tokenizer-12hz-Q4_K_M.gguf; do
    if [[ ! -f "$destino/.modelos/$archivo" ]]; then
      curl -fL "$modelos/$archivo" -o "$trabajo/$archivo"
      mv "$trabajo/$archivo" "$destino/.modelos/$archivo"
    fi
  done
  cd "$destino/.modelos"
  sha256sum -c <<'SHA256'
4b468ec7b1f62b90ef4ca316c0aa57deadfd54b2cf9651703ea753cedaf04226  qwen-talker-0.6b-base-Q4_K_M.gguf
cf3788b4d50aaa665fb6e57c170396aae03a3555fea52d2b5d0cda902d658039  qwen-tokenizer-12hz-Q4_K_M.gguf
SHA256

  cd "$destino"
  python3 - <<'PY'
from pathlib import Path
from zipfile import ZipFile

with ZipFile("voz-qwen-reutilizable.zip") as archive:
    Path(".modelos/ref.wav").write_bytes(archive.read("voz/referencia.wav"))
    Path(".modelos/ref.txt").write_bytes(archive.read("voz/referencia.txt"))
PY
)
```

## Narrar un guion

Guarda las palabras que quieres narrar en un archivo UTF-8, con un párrafo por idea. Elige un nombre de salida que aún no exista.

```bash
python3 narrar.py guion.txt narracion.mp3
```

Desde otro proyecto también puedes llamar el script por su ruta absoluta:

```bash
python3 /ruta/a/narrador-voz/narrar.py guion.txt narracion.mp3
```

También admite salida `.wav`. Conserva las carpetas `.runtime` y `.modelos` junto al script. Si cambias de máquina, recompila el motor allí para esa CPU.

- [ZIP de la referencia](voz-qwen-reutilizable.zip). Incluye el WAV corto y su transcripción, además de los archivos `.spk` y `.rvq` para quienes prefieran usar `qwen-tts` directamente.
- [Grabación original completa](full.mp3). Es el respaldo del que se extrajo la referencia corta.
- [Muestra aprobada](audio-palomitas-voz-directa.mp3).
