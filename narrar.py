#!/usr/bin/env python3
"""Genera locuciones en español con la voz de referencia full.mp3, en local."""

import argparse
import os
from pathlib import Path
import re
import subprocess
import tempfile
import wave

ROOT = Path(__file__).resolve().parent
RUNTIME = ROOT / '.runtime'
MODELS = ROOT / '.modelos'
RATE = 24_000
MAX_WORDS = 55

def narration_blocks(text):
    for paragraph in re.split(r'\n\s*\n', text.strip()):
        sentences = re.split(r'(?<=[.!?…])\s+', ' '.join(paragraph.split()))
        pending = []
        for sentence in sentences:
            words = sentence.split()
            if pending and len(pending) + len(words) > MAX_WORDS:
                yield ' '.join(pending), 0.30
                pending = []
            while len(words) > MAX_WORDS:
                yield ' '.join(words[:MAX_WORDS]), 0.25
                words = words[MAX_WORDS:]
            pending.extend(words)
        if pending:
            yield ' '.join(pending), 0.45

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('guion', type=Path, help='Archivo de texto UTF-8 con la narración')
    parser.add_argument('audio', type=Path, help='Ruta de salida .mp3 o .wav')
    args = parser.parse_args()
    output = args.audio.absolute()
    suffix = output.suffix.lower()
    if suffix not in ('.mp3', '.wav'):
        parser.error('La salida debe terminar en .mp3 o .wav.')
    if os.path.lexists(output):
        parser.error(f'La salida ya existe: {output}')
    if not output.parent.is_dir():
        parser.error(f'No existe el directorio de salida: {output.parent}')
    blocks = list(narration_blocks(args.guion.read_text(encoding='utf-8-sig')))
    if not blocks:
        parser.error('El guion está vacío.')

    required = (
        RUNTIME / 'qwen-tts',
        MODELS / 'qwen-talker-0.6b-base-Q4_K_M.gguf',
        MODELS / 'qwen-tokenizer-12hz-Q4_K_M.gguf',
        MODELS / 'ref.wav',
        MODELS / 'ref.txt',
    )
    missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
    if missing:
        parser.error('Faltan ' + ', '.join(missing) + '. Completa la instalación indicada en README.md.')

    environment = os.environ.copy()
    environment['LD_LIBRARY_PATH'] = os.pathsep.join(
        str(value) for value in (RUNTIME, environment.get('LD_LIBRARY_PATH')) if value
    )
    command = [
        str(RUNTIME / 'qwen-tts'), '--device', 'CPU',
        '--model', str(MODELS / 'qwen-talker-0.6b-base-Q4_K_M.gguf'),
        '--codec', str(MODELS / 'qwen-tokenizer-12hz-Q4_K_M.gguf'),
        '--ref-wav', str(MODELS / 'ref.wav'), '--ref-text', str(MODELS / 'ref.txt'),
        '--lang', 'Spanish', '--seed', '172', '--temp', '0.64', '--max-new', '400',
    ]

    with tempfile.TemporaryDirectory(prefix='.narracion-', dir=output.parent) as tmp:
        temporary = Path(tmp)
        joined = temporary / 'narracion.wav'
        with wave.open(str(joined), 'wb') as audio:
            audio.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
            for number, (text, pause) in enumerate(blocks, 1):
                part = temporary / f'{number:03d}.wav'
                print(f'Narrando bloque {number} de {len(blocks)}.', flush=True)
                result = subprocess.run(
                    [*command, '-o', str(part)], input=text + '\n',
                    text=True, capture_output=True, env=environment,
                )
                if result.returncode:
                    raise RuntimeError(f'Falló el bloque {number}:\n{result.stderr[-4000:]}')
                with wave.open(str(part), 'rb') as pcm:
                    if (pcm.getnchannels(), pcm.getsampwidth(), pcm.getframerate()) != (1, 2, RATE):
                        raise RuntimeError(f'El formato de audio del bloque {number} no es válido.')
                    frames = pcm.getnframes()
                    if not 0.2 <= frames / RATE < 31.9:
                        raise RuntimeError(f'El bloque {number} podría estar vacío o cortado.')
                    audio.writeframes(pcm.readframes(frames))
                if number != len(blocks):
                    audio.writeframes(bytes(round(RATE * pause) * 2))

        final = temporary / ('resultado' + suffix)
        codec = ['-c:a', 'libmp3lame', '-b:a', '192k'] if suffix == '.mp3' else ['-c:a', 'pcm_s16le']
        subprocess.run(
            ['ffmpeg', '-nostdin', '-v', 'error', '-i', str(joined), '-af',
             'highpass=f=60,atempo=0.96,loudnorm=I=-16:TP=-1.5:LRA=8',
             '-ar', '44100', *codec, str(final)],
            check=True,
        )
        output.hardlink_to(final)
    print(output)

if __name__ == '__main__':
    main()
