import os, subprocess, tempfile, math, uuid
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
import wave

W,H = 1080,1920
FPS = 30

BRAND = {
    'yellow': (255, 212, 0, 255),
    'red': (239, 58, 48, 255),
    'blue': (0, 146, 255, 255),
    'white': (255,255,255,255),
    'dark': (20,22,30,230)
}

FONT_BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONT_REG = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'

def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr[-2500:])
    return p

def make_synthetic_music(path, duration=15, bpm=124):
    sr=44100
    t=np.linspace(0,duration,int(sr*duration),endpoint=False)
    beat=np.zeros_like(t)
    spb=60/bpm
    for i in range(int(duration/spb)+2):
        start=int(i*spb*sr)
        length=int(0.08*sr)
        if start+length<len(beat):
            env=np.exp(-np.linspace(0,5,length))
            beat[start:start+length]+=0.8*np.sin(2*np.pi*90*np.arange(length)/sr)*env
    melody=0.14*np.sin(2*np.pi*523*t)+0.10*np.sin(2*np.pi*659*t)+0.08*np.sin(2*np.pi*784*t)
    clap=np.zeros_like(t)
    for i in range(int(duration/spb)+2):
        start=int((i*spb+spb/2)*sr)
        length=int(0.035*sr)
        if start+length<len(clap):
            noise=np.random.default_rng(i).normal(0,1,length)
            clap[start:start+length]+=0.18*noise*np.exp(-np.linspace(0,8,length))
    audio=(beat+melody+clap)
    audio=np.tanh(audio*1.2)
    audio=(audio*32767).astype(np.int16)
    with wave.open(path,'wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes(audio.tobytes())

def card_overlay(text, subtitle=None, style='hero', out='overlay.png'):
    img=Image.new('RGBA',(W,H),(0,0,0,0))
    d=ImageDraw.Draw(img)
    if style=='hero':
        y=290; fs=86; subfs=44
        f=ImageFont.truetype(FONT_BOLD,fs); sf=ImageFont.truetype(FONT_BOLD,subfs)
        lines=text.split('\n')
        for line in lines:
            bbox=d.textbbox((0,0),line,font=f,stroke_width=5)
            x=(W-(bbox[2]-bbox[0]))//2
            d.text((x+5,y+7),line,font=f,fill=(0,0,0,160),stroke_width=6,stroke_fill=(0,0,0,150))
            d.text((x,y),line,font=f,fill=BRAND['yellow'],stroke_width=5,stroke_fill=(75,15,130,255))
            y+=100
        if subtitle:
            bbox=d.textbbox((0,0),subtitle,font=sf,stroke_width=4)
            x=(W-(bbox[2]-bbox[0]))//2
            d.rounded_rectangle([x-35,y+20,x+bbox[2]-bbox[0]+35,y+92], radius=34, fill=(255,255,255,235))
            d.text((x,y+32),subtitle,font=sf,fill=BRAND['red'])
    elif style=='badge':
        x1,y1,x2,y2=75,650,1005,910
        d.rounded_rectangle([x1+8,y1+10,x2+8,y2+10], radius=62, fill=(0,0,0,120))
        d.rounded_rectangle([x1,y1,x2,y2], radius=62, fill=(255,250,240,242), outline=BRAND['red'], width=12)
        f=ImageFont.truetype(FONT_BOLD,78); sf=ImageFont.truetype(FONT_BOLD,44)
        for i,line in enumerate(text.split('\n')):
            bbox=d.textbbox((0,0),line,font=f,stroke_width=3)
            x=(W-(bbox[2]-bbox[0]))//2; y=y1+48+i*90
            d.text((x,y),line,font=f,fill=BRAND['red'],stroke_width=3,stroke_fill=(255,255,255,255))
        if subtitle:
            bbox=d.textbbox((0,0),subtitle,font=sf)
            d.text(((W-(bbox[2]-bbox[0]))//2,y1+195),subtitle,font=sf,fill=(30,30,45,255))
    elif style=='offers':
        f=ImageFont.truetype(FONT_BOLD,55)
        items=[s.strip() for s in text.split('|')]
        y=430
        for item in items:
            d.rounded_rectangle([90,y,990,y+110], radius=32, fill=(255,255,255,235), outline=(255,212,0,255), width=5)
            d.text((132,y+28),item,font=f,fill=(28,28,42,255),stroke_width=1,stroke_fill=(255,255,255,255))
            y+=135
    elif style=='cta':
        d.rectangle([0,0,W,H], fill=(0,0,0,70))
        f=ImageFont.truetype(FONT_BOLD,86); sf=ImageFont.truetype(FONT_BOLD,42); small=ImageFont.truetype(FONT_REG,32)
        title='VISIT TODAY!'
        bbox=d.textbbox((0,0),title,font=f,stroke_width=5)
        d.text(((W-(bbox[2]-bbox[0]))//2,360),title,font=f,fill=BRAND['yellow'],stroke_width=5,stroke_fill=(130,25,165,255))
        phone='📞 9281101616'
        bbox=d.textbbox((0,0),phone,font=sf)
        d.rounded_rectangle([160,520,920,615], radius=48, fill=BRAND['red'])
        d.text(((W-(bbox[2]-bbox[0]))//2,542),phone,font=sf,fill=BRAND['white'])
        addr='3rd Floor, Vantage Mall\nKalimandir, Bandlaguda Jagir\nHyderabad - 500091'
        y=690
        for line in addr.split('\n'):
            bbox=d.textbbox((0,0),line,font=small)
            d.text(((W-(bbox[2]-bbox[0]))//2,y),line,font=small,fill=BRAND['white'],stroke_width=2,stroke_fill=(0,0,0,180))
            y+=44
        tagline='Give your child memories, not more screen time.'
        bbox=d.textbbox((0,0),tagline,font=small)
        d.text(((W-(bbox[2]-bbox[0]))//2,1010),tagline,font=small,fill=BRAND['yellow'])
    img.save(out)
    return out

def logo_prepare(src, out):
    if not src or not os.path.exists(src): return None
    im=Image.open(src).convert('RGBA')
    im.thumbnail((430,260), Image.LANCZOS)
    canvas=Image.new('RGBA',(460,290),(0,0,0,0))
    x=(460-im.width)//2; y=(290-im.height)//2
    # soft white plate behind logo for visibility
    plate=Image.new('RGBA',(460,290),(0,0,0,0))
    pd=ImageDraw.Draw(plate)
    pd.rounded_rectangle([10,10,450,280], radius=45, fill=(255,255,255,225))
    canvas.alpha_composite(plate)
    canvas.alpha_composite(im,(x,y))
    canvas.save(out)
    return out

def normalize_clip(src, out, duration=3.0, start=0):
    vf=f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,eq=brightness=0.03:contrast=1.11:saturation=1.22,unsharp=5:5:0.6"
    run(['ffmpeg','-y','-ss',str(start),'-t',str(duration),'-i',src,'-vf',vf,'-r',str(FPS),'-an','-c:v','libx264','-pix_fmt','yuv420p','-preset','veryfast',out])

def concat_clips(clips, out):
    listfile=Path(out).with_suffix('.txt')
    listfile.write_text('\n'.join([f"file '{c}'" for c in clips]))
    run(['ffmpeg','-y','-f','concat','-safe','0','-i',str(listfile),'-c','copy',out])

def render(video_paths, logo_path, output_path, music_path=None, business_name="Sim & Sam's Bandlaguda", duration=15):
    work=Path(tempfile.mkdtemp(prefix='simsam_agent_'))
    # Make five punchy segments, looping source clips if fewer provided.
    seg_durations=[2.6,3.0,3.0,3.0,3.4]
    segs=[]
    for i,dur in enumerate(seg_durations):
        src=video_paths[i % len(video_paths)]
        seg=str(work/f'seg{i}.mp4')
        normalize_clip(src, seg, dur, start=0)
        segs.append(seg)
    base=str(work/'base.mp4'); concat_clips(segs, base)
    overlays=[]
    overlays.append(card_overlay('What if your child\nforgot the phone?', 'and started playing again ❤️', 'hero', str(work/'o1.png')))
    overlays.append(card_overlay('100%\nGADGET FREE ZONE', 'Run • Jump • Explore • Laugh', 'badge', str(work/'o2.png')))
    overlays.append(card_overlay('🎂 Birthday Parties|👨‍👩‍👧 Group Visit Offers|🚌 School Picnic Discounts|🎉 Weekday Special Deals', style='offers', out=str(work/'o3.png')))
    overlays.append(card_overlay('', style='cta', out=str(work/'o4.png')))
    logo=logo_prepare(logo_path, str(work/'logo.png'))
    if music_path is None:
        music_path=str(work/'music.wav'); make_synthetic_music(music_path, duration=16)
    inputs=['-i',base]
    for o in overlays: inputs += ['-i',o]
    if logo: inputs += ['-i',logo]
    inputs += ['-i',music_path]
    logo_idx=5 if logo else None
    audio_idx=6 if logo else 5
    # scale-in style overlays and permanent logo top center
    fc=[]
    fc.append('[0:v]format=rgba[v0]')
    fc.append('[v0][1:v]overlay=x=(W-w)/2:y=0:enable=between(t\,0\,3.2)[v1]')
    fc.append('[v1][2:v]overlay=x=(W-w)/2:y=0:enable=between(t\,3.2\,7.0)[v2]')
    fc.append('[v2][3:v]overlay=x=(W-w)/2:y=0:enable=between(t\,7.0\,11.2)[v3]')
    fc.append('[v3][4:v]overlay=x=(W-w)/2:y=0:enable=between(t\,11.2\,15.0)[v4]')
    if logo:
        fc.append(f'[v4][{logo_idx}:v]overlay=x=(W-w)/2:y=65:enable=gte(t\,0.35)[vout]')
        vmap='[vout]'
    else:
        vmap='[v4]'
    cmd=['ffmpeg','-y']+inputs+['-filter_complex',';'.join(fc),'-map',vmap,'-map',f'{audio_idx}:a','-t',str(duration),'-c:v','libx264','-pix_fmt','yuv420p','-preset','veryfast','-c:a','aac','-shortest',output_path]
    run(cmd)
    return output_path
