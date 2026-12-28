# -*- coding: utf-8 -*-
"""Ghép 1680 frame PNG + master.wav thành MP4 1080x1920, 30 fps, 56.0s (H.264 + AAC).

Chạy:
  python3 build_video.py                       # xuất chính thức vào 09-kho-phim/
  python3 build_video.py --out /duong/dan/preview.mp4 --preset veryfast --crf 21
"""
import os
import sys
import json
import argparse
import subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
FF = "ffmpeg"
FP = "ffprobe"
FPS = 30
TOTAL = 56.0
NFRAMES = int(round(FPS * TOTAL))
W, H = 1080, 1920


def run(cmd):
    print("+", " ".join(cmd), flush=True)
    return subprocess.run(cmd, check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", default=os.path.join(ROOT, "07-render", "cache", "full_frames"))
    ap.add_argument("--audio", default=os.path.join(ROOT, "08-am-thanh", "master.wav"))
    ap.add_argument("--out", default=os.path.join(ROOT, "09-kho-phim", "xu-muc-tap01-ngay1-bong-toi-dau-tien.mp4"))
    ap.add_argument("--crf", default="18")
    ap.add_argument("--preset", default="medium")
    ap.add_argument("--audio-bitrate", default="192k")
    args = ap.parse_args()

    # kiểm tra đủ frame
    missing = [i for i in range(NFRAMES) if not os.path.exists(os.path.join(args.frames, "f_%04d.png" % i))]
    if missing:
        print("THIẾU FRAME:", len(missing), "vd", missing[:10])
        sys.exit(1)
    if not os.path.exists(args.audio):
        print("THIẾU AUDIO:", args.audio)
        sys.exit(1)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)

    cmd = [
        FF, "-y", "-hide_banner", "-loglevel", "warning", "-stats",
        "-framerate", str(FPS), "-start_number", "0",
        "-i", os.path.join(args.frames, "f_%04d.png"),
        "-i", args.audio,
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", args.preset, "-crf", str(args.crf),
        "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.2",
        "-x264-params", "keyint=60:min-keyint=30:scenecut=0",
        "-r", str(FPS), "-g", "60",
        "-c:a", "aac", "-b:a", args.audio_bitrate, "-ar", "48000", "-ac", "2",
        "-t", "%.3f" % TOTAL,
        "-movflags", "+faststart",
        "-metadata", "title=XỨ MỰC — Tập 01: Ngày 1 — Bóng Tối Đầu Tiên",
        args.out,
    ]
    run(cmd)

    # kiểm tra kết quả
    pr = subprocess.run([FP, "-v", "error", "-show_entries",
                         "format=duration,size,bit_rate:stream=index,codec_name,codec_type,width,height,r_frame_rate,pix_fmt,sample_rate,channels",
                         "-of", "json", args.out], capture_output=True, text=True, check=True)
    info = json.loads(pr.stdout)
    print(json.dumps(info, ensure_ascii=False, indent=1))
    print("ĐÃ XUẤT:", args.out, "%.1f MB" % (os.path.getsize(args.out) / 1e6), flush=True)


if __name__ == "__main__":
    main()
