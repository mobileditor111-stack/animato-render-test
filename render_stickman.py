"""Animato token-pool test: draws a short stickman animation frame by frame and encodes it to MP4 (like a Code to stickman job, but small)."""
import math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SECONDS = 1280, 720, 30, 6
N = FPS * SECONDS
GROUND = 560
BG, INK, ACC = (18, 14, 36), (237, 233, 254), (124, 92, 255)

def font(size):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"):
        try: return ImageFont.truetype(f, size)
        except OSError: pass
    try: return ImageFont.load_default(size=size)
    except TypeError: return ImageFont.load_default()

BIG, SMALL = font(44), font(24)

def limb(d, x, y, angle, length):
    x2, y2 = x + length * math.sin(angle), y + length * math.cos(angle)
    d.line((x, y, x2, y2), fill=INK, width=9, joint="curve")
    d.ellipse((x2 - 4, y2 - 4, x2 + 4, y2 + 4), fill=INK)
    return x2, y2

def stickman(d, x, t, walking, wave):
    sw = math.sin(t * 2 * math.pi * 1.6) if walking else 0.0
    bob = abs(sw) * 6 if walking else 0.0
    hip = (x, GROUND - 150 - bob)
    neck = (x, hip[1] - 120)
    # legs (two segments each)
    for s in (1, -1):
        a = s * (0.5 * sw if walking else 0.22)
        kx, ky = limb(d, hip[0], hip[1], a, 78)
        limb(d, kx, ky, a - (0.4 * max(0.0, -s * sw) if walking else 0), 74)
    d.line((hip, neck), fill=INK, width=10)
    # arms
    ex, ey = limb(d, neck[0], neck[1] + 12, -(0.4 + 0.5 * sw), 58)
    limb(d, ex, ey, -(0.15 + 0.5 * sw), 55)
    if wave:
        ex, ey = limb(d, neck[0], neck[1] + 12, math.pi - 0.9, 60)
        limb(d, ex, ey, math.pi - 0.25 + 0.5 * math.sin(t * 2 * math.pi * 2.5), 55)
    else:
        ex, ey = limb(d, neck[0], neck[1] + 12, 0.4 - 0.5 * sw, 58)
        limb(d, ex, ey, 0.15 - 0.5 * sw, 55)
    hx, hy = neck[0], neck[1] - 44
    d.ellipse((hx - 40, hy - 40, hx + 40, hy + 40), outline=INK, width=9, fill=BG)
    d.ellipse((hx - 16, hy - 8, hx - 8, hy), fill=INK); d.ellipse((hx + 8, hy - 8, hx + 16, hy), fill=INK)
    d.arc((hx - 18, hy - 6, hx + 18, hy + 22), 20, 160, fill=INK, width=5)

def frame(i):
    t = i / FPS
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle((0, GROUND, W, H), fill=(27, 21, 52)); d.line((0, GROUND, W, GROUND), fill=ACC, width=4)
    walk_end = 3.6
    x = 180 + (W / 2 - 180) * min(1.0, t / walk_end)
    stickman(d, x, t, walking=t < walk_end, wave=t >= walk_end)
    if t >= walk_end:
        a = min(1.0, (t - walk_end) / 0.4)
        msg = "Animato render test"
        tw = d.textlength(msg, font=BIG)
        col = tuple(int(BG[k] + (INK[k] - BG[k]) * a) for k in range(3))
        d.text(((W - tw) / 2, 90), msg, font=BIG, fill=col)
    d.text((24, H - 44), f"frame {i + 1}/{N}", font=SMALL, fill=(167, 159, 201))
    return img

out = sys.argv[1] if len(sys.argv) > 1 else "test-render.mp4"
ff = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
for i in range(N):
    ff.stdin.write(frame(i).tobytes())
ff.stdin.close()
sys.exit(ff.wait())
