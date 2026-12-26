Este proyecto usa narrar.py y los archivos de referencia incluidos para generar narraciones en español con la voz de full.mp3, sin usar una clave de ElevenLabs.
```bash
git clone https://github.com/Jonathan-tech-glich/hi-new.git narrador-voz
cd narrador-voz
```
Necesitas Linux, Python 3, Git, cmake, un compilador C++ y ffmpeg. En Ubuntu o Debian puedes instalar las herramientas así:
```bash
sudo apt update
sudo apt install -y git cmake build-essential ffmpeg python3
```
Luego ejecuta:
```bash
git clone --recursive https://github.com/bear1643/qwentts.cpp.git /tmp/qwentts.cpp
cd /tmp/qwentts.cpp
git checkout f7e9ad57e01b2fb6a3f55785d683e09a19cc0153
git submodule update --init --recursive
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j2
```
Descarga los archivos del modelo Qwen3-TTS 0.6B Base desde el mirror indicado en el README del repositorio y colócalos en .modelos/, junto con el tokenizer. Extrae referencia.wav y referencia.txt del ZIP voz-qwen-reutilizable.zip y guárdalos también en .modelos/.
Guarda el guion en un archivo de texto, por ejemplo guion.txt, y ejecuta:
```bash
python3 narrar.py guion.txt narracion.mp3
```
También puedes llamar el script desde otro proyecto usando la ruta completa:
```bash
python3 /ruta/a/narrador-voz/narrar.py guion.txt narracion.mp3
```
El README del repositorio contiene los enlaces de descarga y la configuración completa del modelo: [abrir README.md en GitHub](https://github.com/Jonathan-tech-glich/hi-new/blob/main/README.md).
