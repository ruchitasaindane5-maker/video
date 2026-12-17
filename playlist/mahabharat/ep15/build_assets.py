#!/usr/bin/env python3
"""Rebuild Episode 15 crops and labelled historical-art composites.

Run from the repository root after installing Pillow. The generated base art
and the historical search-result preview must already exist; this script does
not generate or download images.
"""
from pathlib import Path
import subprocess
import tempfile
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

ROOT = Path('assets/mahabharat-ep15-full')
SHORT = Path('assets/mahabharat-ep15-short')
SHORT.mkdir(parents=True, exist_ok=True)

# Source, filename, horizontal crop centre. The source illustrations have no
# text except where indicated; crops are deterministic reframings, not new art.
PORTRAITS = [
    ('02-virata-court.jpg', '02-virata-court.jpg', 0.55),
    ('03-bhima-kitchen.jpg', '03-bhima-kitchen.jpg', 0.50),
    ('04-brihannala-teaches.jpg', '04-brihannala-teaches.jpg', 0.36),
    ('05-sairandhri.jpg', '05-sairandhri.jpg', 0.57),
    ('06-draupadi-resists.jpg', '06-draupadi-resists.jpg', 0.65),
    ('07-night-confrontation.jpg', '07-night-confrontation.jpg', 0.50),
    # The uncropped generation put a blue charioteer in the raid. Exclude
    # that misleading character: Krishna did not drive this cattle raid.
    ('08-cattle-raid.jpg', '08-cattle-raid.jpg', 1.00),
    ('09-arjuna-reveals.jpg', '09-arjuna-reveals.jpg', 0.36),
    ('09-arjuna-reveals.jpg', '09-uttar-close.jpg', 0.72),
    ('10-gandiva-battle.jpg', '10-gandiva-battle.jpg', 0.37),
]
for src, dst, center in PORTRAITS:
    with Image.open(ROOT / src) as im:
        ImageOps.fit(im.convert('RGB'), (1080, 1920), centering=(center, 0.5),
                     method=Image.Resampling.LANCZOS).save(SHORT / dst, quality=92)

# Context label bridges the short edit to the unintroduced army. It is on-screen
# context, not a claim that the narrator reads these words.
raid = Image.open(SHORT / '08-cattle-raid.jpg').convert('RGBA')
overlay = Image.new('RGBA', raid.size)
ImageDraw.Draw(overlay).rounded_rectangle((245, 190, 835, 305), radius=15, fill=(4, 5, 6, 195))
# FFmpeg's HarfBuzz-enabled drawtext shapes Hindi even when Pillow lacks RAQM.
with tempfile.TemporaryDirectory(prefix='ep15-art-') as tmp:
    tmp = Path(tmp)
    background, text = tmp / 'raid.png', tmp / 'label.txt'
    Image.alpha_composite(raid, overlay).convert('RGB').save(background)
    text.write_text('कौरवों का धावा', encoding='utf-8')
    filt = (f"drawtext=fontfile=tools/fonts/NotoSansDevanagari-Bold.ttf:"
            f"textfile={text}:fontcolor=0xFFEEB5:fontsize=56:x=(w-text_w)/2:y=215")
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-v', 'error', '-i', str(background),
                    '-vf', filt, '-frames:v', '1', '-update', '1',
                    str(SHORT / '08-cattle-raid-labelled.jpg')], check=True)

# Landscape details for later use in the Full: each remains an explicitly
# identified crop of the base illustration, not a new image or a real photo.
DETAILS = [
    ('02-virata-court.jpg', '21-virata-close.jpg', .56),
    ('03-bhima-kitchen.jpg', '22-kitchen-close.jpg', .50),
    ('04-brihannala-teaches.jpg', '23-teacher-close.jpg', .48),
    ('05-sairandhri.jpg', '24-sairandhri-close.jpg', .35),
    ('06-draupadi-resists.jpg', '25-confrontation-close.jpg', .63),
    ('07-night-confrontation.jpg', '26-duel-close.jpg', .5),
    ('09-arjuna-reveals.jpg', '28-reveal-close.jpg', .48),
    ('10-gandiva-battle.jpg', '29-battle-close.jpg', .38),
]
for src, dst, center in DETAILS:
    with Image.open(ROOT / src) as im:
        im = im.convert('RGB')
        w, h = im.size
        crop_w, crop_h = int(w * .78), int(h * .78)
        x = max(0, min(w - crop_w, int(w * center - crop_w / 2)))
        y = (h - crop_h) // 2
        im.crop((x, y, x+crop_w, y+crop_h)).resize((w, h), Image.Resampling.LANCZOS).save(ROOT / dst, quality=92)

# An especially tight cattle-only landscape detail removes the generation's
# misplaced blue charioteer. Preserve the AI original for full provenance, but
# use this crop rather than the misleading uncropped image in the episode.
with Image.open(ROOT / '08-cattle-raid.jpg') as im:
    im = im.convert('RGB')
    w, h = im.size
    im.crop((int(w*.538), int(h*.534), w, h)).resize((w, h), Image.Resampling.LANCZOS).save(ROOT / '27-cattle-close.jpg', quality=92)

# 1899 illustration sourced as a low-resolution search preview. Preserve the
# entire artwork, frame it over a dark blurred illustrative background, and
# label it as historical art, never historical footage.
source = Image.open(ROOT / 'source/uttara-arjuna-search-preview.jpg').convert('RGB')
back = Image.open(ROOT / '09-arjuna-reveals.jpg').convert('RGB')
for canvas, output, max_h, top in [
    ((1920, 1080), ROOT / '11-uttara-arjuna-historic.jpg', 800, 95),
    ((1080, 1920), SHORT / '11-uttara-arjuna-historic.jpg', 1250, 285),
]:
    bg = ImageOps.fit(back, canvas, method=Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(30))
    bg = ImageEnhance.Brightness(bg).enhance(.38)
    art = ImageOps.contain(source, (int(canvas[0]*.82), max_h), Image.Resampling.LANCZOS)
    x = (canvas[0] - art.width) // 2
    draw = ImageDraw.Draw(bg)
    draw.rectangle((x-8, top-8, x+art.width+8, top+art.height+8), fill='#cfb26a', outline='#f1dd9e', width=3)
    bg.paste(art, (x, top))
    title_font = ImageFont.truetype('DejaVuSans-Bold.ttf', 24 if canvas[0] == 1920 else 31)
    title = 'HISTORIC ART  |  E. S. HARDY, 1899'
    bbox = draw.textbbox((0, 0), title, font=title_font)
    tw = bbox[2] - bbox[0]
    draw.text(((canvas[0]-tw)//2, top-52), title, font=title_font, fill='#ffeca7', stroke_width=1, stroke_fill='#111111')
    bg.save(output, quality=93)

print('Rebuilt Episode 15 detail crops, portrait assets and labelled historic-art composites.')
