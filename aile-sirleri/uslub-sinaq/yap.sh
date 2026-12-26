#!/bin/bash
# hər iki üslubu ardıcıl render edir:  yap.sh <kasaba aləti qovluğu>
cd "$(dirname "$0")"; for v in a b; do uv run --script cek.py "$1" yap $v; ffmpeg -v error -y -i uslub-$v.mp4 -c:v libx264 -preset medium -crf 21 -maxrate 10M -bufsize 20M -c:a copy -movflags +faststart .kasaba/$v.mp4 && mv .kasaba/$v.mp4 uslub-$v.mp4; done
