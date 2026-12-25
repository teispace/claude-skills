#!/usr/bin/env bash
set -euo pipefail
ffmpeg -v error -f lavfi -i testsrc2=s=1280x720:r=30:d=8 -f lavfi -i sine=220:d=8:r=48000 -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest clip.mp4
