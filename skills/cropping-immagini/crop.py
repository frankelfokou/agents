#!/usr/bin/env python3
"""Ritaglia una sottosezione rettangolare da un'immagine.

L'immagine sorgente non viene mai modificata: il risultato è sempre un file nuovo.

Uso:
    python3 crop.py <sorgente> <destinazione> --x X --y Y --width W --height H

Per i PNG usa solo la libreria standard di Python (nessuna dipendenza).
Per altri formati (JPEG, WEBP, ...) usa Pillow se disponibile.

Coordinate: x, y = angolo superiore sinistro, origine in alto a sinistra.
"""

from __future__ import annotations

import argparse
import struct
import sys
import zlib
from pathlib import Path


def _read_png(path: Path) -> tuple[int, int, list[bytes]]:
    """Legge un PNG e restituisce (larghezza, altezza, righe di pixel RGBA)."""
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Non è un file PNG valido")

    pos = 8
    width = height = None
    bit_depth = color_type = None
    idat = bytearray()

    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos : pos + 4])
        chunk_type = data[pos + 4 : pos + 8]
        chunk_data = data[pos + 8 : pos + 8 + length]
        pos += 12 + length

        if chunk_type == b"IHDR":
            width, height, bit_depth, color_type = struct.unpack(">IIBB", chunk_data[:10])
        elif chunk_type == b"IDAT":
            idat.extend(chunk_data)
        elif chunk_type == b"IEND":
            break

    if width is None or height is None:
        raise ValueError("IHDR mancante")
    if bit_depth != 8:
        raise ValueError(f"Profondità di bit non supportata: {bit_depth} (atteso 8)")

    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(color_type)
    if channels is None:
        raise ValueError(f"Tipo colore non supportato: {color_type}")

    raw = zlib.decompress(bytes(idat))
    stride = width * channels
    rows: list[bytes] = []
    prev = bytearray(stride)

    offset = 0
    for _ in range(height):
        filter_type = raw[offset]
        offset += 1
        line = bytearray(raw[offset : offset + stride])
        offset += stride

        if filter_type == 1:  # Sub
            for i in range(channels, stride):
                line[i] = (line[i] + line[i - channels]) & 0xFF
        elif filter_type == 2:  # Up
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif filter_type == 3:  # Average
            for i in range(stride):
                left = line[i - channels] if i >= channels else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif filter_type == 4:  # Paeth
            for i in range(stride):
                a = line[i - channels] if i >= channels else 0
                b = prev[i]
                c = prev[i - channels] if i >= channels else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pred = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pred) & 0xFF
        elif filter_type != 0:
            raise ValueError(f"Filtro PNG non supportato: {filter_type}")

        rows.append(bytes(line))
        prev = line

    return width, height, rows


def _write_png(path: Path, width: int, height: int, rows: list[bytes]) -> None:
    """Scrive un PNG RGBA a partire dalle righe di pixel."""
    raw = bytearray()
    for row in rows:
        raw.append(0)  # filtro None
        raw.extend(row)

    def chunk(tag: bytes, payload: bytes) -> bytes:
        return (
            struct.pack(">I", len(payload))
            + tag
            + payload
            + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)
        )

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    path.write_bytes(png)


def _to_rgba(row: bytes, channels: int) -> bytes:
    """Converte una riga nel formato RGBA."""
    if channels == 4:
        return row
    out = bytearray()
    for i in range(0, len(row), channels):
        px = row[i : i + channels]
        if channels == 1:
            out.extend((px[0], px[0], px[0], 255))
        elif channels == 2:
            out.extend((px[0], px[0], px[0], px[1]))
        elif channels == 3:
            out.extend((px[0], px[1], px[2], 255))
    return bytes(out)


def crop_png(src: Path, dst: Path, x: int, y: int, w: int, h: int) -> None:
    width, height, rows = _read_png(src)

    if x < 0 or y < 0 or w <= 0 or h <= 0:
        raise ValueError("Coordinate o dimensioni non valide")
    if x + w > width or y + h > height:
        raise ValueError(
            f"Il ritaglio ({x},{y},{w}x{h}) esce dai bordi dell'immagine ({width}x{height})"
        )

    # Determina i canali dal tipo colore rileggendo l'header
    data = src.read_bytes()
    color_type = data[25]
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color_type]

    cropped = [_to_rgba(rows[y + j][x * channels : (x + w) * channels], channels) for j in range(h)]
    _write_png(dst, w, h, cropped)


def crop_pillow(src: Path, dst: Path, x: int, y: int, w: int, h: int) -> None:
    from PIL import Image  # type: ignore

    with Image.open(src) as img:
        if x + w > img.width or y + h > img.height:
            raise ValueError(
                f"Il ritaglio ({x},{y},{w}x{h}) esce dai bordi dell'immagine "
                f"({img.width}x{img.height})"
            )
        img.crop((x, y, x + w, y + h)).save(dst)


def main() -> int:
    parser = argparse.ArgumentParser(description="Ritaglia una porzione di un'immagine.")
    parser.add_argument("sorgente", type=Path)
    parser.add_argument("destinazione", type=Path)
    parser.add_argument("--x", type=int, required=True)
    parser.add_argument("--y", type=int, required=True)
    parser.add_argument("--width", type=int, required=True)
    parser.add_argument("--height", type=int, required=True)
    args = parser.parse_args()

    if not args.sorgente.is_file():
        print(f"Errore: sorgente non trovata: {args.sorgente}", file=sys.stderr)
        return 1
    if args.sorgente.resolve() == args.destinazione.resolve():
        print("Errore: sorgente e destinazione coincidono", file=sys.stderr)
        return 1

    try:
        if args.sorgente.suffix.lower() == ".png":
            crop_png(args.sorgente, args.destinazione, args.x, args.y, args.width, args.height)
        else:
            crop_pillow(args.sorgente, args.destinazione, args.x, args.y, args.width, args.height)
    except ImportError:
        print(
            "Errore: per i formati non PNG serve Pillow (pip install Pillow)",
            file=sys.stderr,
        )
        return 1
    except (ValueError, OSError) as exc:
        print(f"Errore: {exc}", file=sys.stderr)
        return 1

    print(f"Ritaglio creato: {args.destinazione} ({args.width}x{args.height})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
