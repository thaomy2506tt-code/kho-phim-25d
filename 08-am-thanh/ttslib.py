"""Helper edge-tts 7.4.2 với retry; synthesize one text -> mp3 path (cached).
Voice: vi-VN-NamMinhNeural, rate +8% (nguồn), pitch/rate tùy role qua args.
"""
import os, time, asyncio, subprocess, hashlib
import edge_tts

CACHE = os.environ.get(
    "TTS_CACHE_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "tts_cache"),
)
os.makedirs(CACHE, exist_ok=True)

VOICE = "vi-VN-NamMinhNeural"

def _dur(fn):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", fn], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except Exception:
        return None

def synthesize(text, rate="+8%", pitch="+0Hz", volume="+0%", tries=8, sleep=1.5, timeout=12.0):
    """Trả về (path, dur). text không lưu cache nếu fail sau retries."""
    h = hashlib.md5(("%s|%s|%s|%s" % (text, rate, pitch, volume)).encode("utf-8")).hexdigest()[:12]
    key = os.path.join(CACHE, h + ".mp3")
    if os.path.exists(key):
        return key, _dur(key)
    for i in range(tries):
        try:
            c = edge_tts.Communicate(text, VOICE, rate=rate, pitch=pitch, volume=volume,
                                     connect_timeout=5, receive_timeout=12, max_retries=0,
                                     retry_delay=0.3)
            chunks = []
            async def collect():
                async def _stream():
                    async for ch in c.stream():
                        if ch["type"] == "audio":
                            chunks.append(ch["data"])
                await asyncio.wait_for(_stream(), timeout=timeout)
            asyncio.run(collect())
            if not chunks:
                raise RuntimeError("no audio")
            data = b"".join(chunks)
            tmp = key + ".tmp"
            open(tmp, "wb").write(data)
            d = _dur(tmp)
            if d is None or d <= 0:
                raise RuntimeError("bad dur")
            os.replace(tmp, key)
            return key, d
        except Exception:
            time.sleep(sleep)
    raise RuntimeError("fail after %d: %s" % (tries, text))

def measure(text, **kw):
    return synthesize(text, **kw)
