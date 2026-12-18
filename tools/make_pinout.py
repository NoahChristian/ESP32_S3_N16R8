#!/usr/bin/env python3
r"""
make_pinout.py - generate a pinout diagram (SVG) from a pin-data CSV.

Usage:
    python make_pinout.py [pinout.csv] [output.svg]
    (defaults: pinout.csv -> pinout.svg in the current directory)

Example (PowerShell, absolute paths):
    python "C:\path\to\make_pinout.py" "C:\path\to\pinout.csv" "C:\path\to\pinout.svg"

Optional PDF + PNG from the SVG (needs: pip install cairosvg, plus the Cairo library):
    python -c "import cairosvg as c; s=r'C:\path\to\pinout.svg'; c.svg2pdf(url=s, write_to=s[:-4]+'.pdf'); c.svg2png(url=s, write_to=s[:-4]+'.png', scale=2)"

CSV columns (one row per label):
    side      L or R
    pos       header position, 1 = top (22 per side)
    silk      silkscreen text under the hole (set on order=1 rows only)
    order     1 = label nearest the board, increasing outward
    label     text shown in the pill
    category  color key: pwr gnd gpio rtc touch adc uart clk strap jtag spi usb led psram
    corrected Y = draw small circle marker on the pill (else blank)

Example rows:
    side,pos,silk,order,label,category,corrected
    L,4,4,1,GPIO4,gpio,
    L,4,,2,RTC,rtc,
    L,4,,3,TOUCH4,touch,
    L,4,,4,ADC1_3,adc,
"""
# category -> (fill, text, stroke)
C = {
 'pwr': ('#C62828','#FFFFFF',None), 'gnd': ('#111111','#FFFFFF',None),
 'gpio':('#FFD43B','#000000','#8A6D00'), 'rtc': ('#1B5E20','#FFFFFF',None),
 'touch':('#4A148C','#FFFFFF',None), 'adc': ('#0D47A1','#FFFFFF',None),
 'uart':('#263238','#FFFFFF',None), 'clk': ('#FF9800','#000000','#A65F00'),
 'strap':('#AD1457','#FFFFFF',None), 'jtag':('#E0E0E0','#000000','#616161'),
 'spi': ('#B2EBF2','#000000','#00838F'), 'usb': ('#FFFFFF','#000000','#000000'),
 'led': ('#00C853','#000000','#00702E'),
 'psram':('#9E9E9E','#000000','#424242'),
}
F = '*'  # marks a value corrected vs. the original image
import csv, sys
from collections import defaultdict
csv_path = sys.argv[1] if len(sys.argv)>1 else 'pinout.csv'
out_path = sys.argv[2] if len(sys.argv)>2 else 'pinout.svg'
d = {'L':defaultdict(list),'R':defaultdict(list)}
silk = {'L':{},'R':{}}
for r in sorted(csv.DictReader(open(csv_path,newline='',encoding='utf-8-sig')), key=lambda r:(r['side'],int(r['pos']),int(r['order']))):
    if r['silk']: silk[r['side']][int(r['pos'])] = r['silk']
    d[r['side']][int(r['pos'])].append((r['label']+('*' if r['corrected'].strip().upper()=='Y' else ''), r['category']))
left  = [d['L'][p] for p in range(1,max(d['L'])+1)]
right = [d['R'][p] for p in range(1,max(d['R'])+1)]
assert len(left)==len(right)==22
RH, PW, PH, GAP = 40, 104, 26, 6
W = 1640; top = 90
bx0, bx1 = 640, 1000
out=[]
def pill(x,y,label,cat):
    fill,txt,st = C[cat]
    corr = label.endswith('*'); label = label.rstrip('*')
    s = f' stroke="{st}" stroke-width="1.5"' if st else ''
    out.append(f'<rect x="{x}" y="{y}" width="{PW}" height="{PH}" rx="5"{s} fill="{fill}"/>')
    out.append(f'<text x="{x+PW/2}" y="{y+PH/2+5.5}" fill="{txt}" text-anchor="middle">{label}</text>')
    if corr:
        out.append(f'<circle cx="{x+PW-4}" cy="{y+4}" r="5" fill="#FFFFFF" stroke="#000" stroke-width="1.5"/>')
H = top + 22*RH + 125
out.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI, Arial, Helvetica, sans-serif" font-size="15" font-weight="700">')
out.append(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>')
out.append(f'<text x="{W/2}" y="40" text-anchor="middle" font-size="24">ESP32-S3-WROOM-1U Dev Board (lonely binary Gold Edition) — Pinout</text>')
by0, by1 = top-30, top+22*RH+40
cx = (bx0+bx1)/2
SILK = '#FFFFFF'
out.append(f'<rect x="{bx0}" y="{by0}" width="{bx1-bx0}" height="{by1-by0}" rx="14" fill="#2F5D6B"/>')
mx0, mx1, my0, my1, nw = bx0+70, bx1-70, by0+12, by0+262, 72
out.append(f'<path d="M{mx0},{my0} L{mx1-nw},{my0} L{mx1-nw},{my0+nw} L{mx1},{my0+nw} L{mx1},{my1} L{mx0},{my1} Z" fill="#B0B7BC" stroke="#E0E0E0" stroke-width="2" stroke-linejoin="round"/>')
# U.FL connector in the shield notch, top-right, as on the board
ux, uy = mx1-nw/2, my0+nw/2-4
out.append(f'<rect x="{ux-17}" y="{uy-17}" width="34" height="34" rx="3" fill="#D4A017" stroke="#8A6D00" stroke-width="1.5"/>')
out.append(f'<circle cx="{ux}" cy="{uy}" r="12" fill="#E8C35A" stroke="#8A6D00" stroke-width="1.5"/>')
out.append(f'<circle cx="{ux}" cy="{uy}" r="4" fill="#8A6D00"/>')
out.append(f'<text x="{cx}" y="{by0+130}" text-anchor="middle" font-size="18" fill="#000">ESP32-S3-WROOM-1U</text>')
out.append(f'<text x="{cx}" y="{by0+155}" text-anchor="middle" font-size="13" fill="#000">N16R8 · U.FL antenna</text>')
# RGB LED (5050 package), slightly right of center, silk RGB below + RGB@IO48 sideways
lx, ly0, ls = cx+45, top+11*RH, 50
out.append(f'<rect x="{lx-ls/2}" y="{ly0}" width="{ls}" height="{ls}" rx="4" fill="#F2F2F2" stroke="#9E9E9E" stroke-width="1.5"/>')
out.append(f'<path d="M{lx+ls/2-9},{ly0} L{lx+ls/2},{ly0} L{lx+ls/2},{ly0+9} Z" fill="#9E9E9E"/>')
out.append(f'<circle cx="{lx}" cy="{ly0+ls/2}" r="17" fill="#E3E3E3" stroke="#BDBDBD" stroke-width="1.5"/>')
out.append(f'<rect x="{lx-4}" y="{ly0+ls/2-3}" width="8" height="6" fill="#C62828" opacity="0.8"/>')
out.append(f'<text x="{lx+ls/2+6}" y="{ly0+ls+4}" font-size="14" fill="{SILK}">+</text>')
out.append(f'<text x="{lx}" y="{ly0+ls+30}" text-anchor="middle" font-size="16" fill="{SILK}">RGB</text>')
rx_ = bx1-62; ry_ = ly0+ls/2
out.append(f'<text x="{rx_}" y="{ry_}" transform="rotate(-90 {rx_} {ry_})" text-anchor="middle" font-size="16" fill="{SILK}">RGB@IO48</text>')
# BOOT / RESET tactile buttons with silk above
for lbl,xx in (('BOOT',bx0+110),('RESET',bx1-110)):
    yb = by1-175
    out.append(f'<text x="{xx}" y="{yb-10}" text-anchor="middle" font-size="15" fill="{SILK}">{lbl}</text>')
    out.append(f'<rect x="{xx-34}" y="{yb}" width="68" height="40" rx="3" fill="#D6D6D6" stroke="#8E8E8E" stroke-width="1.5"/>')
    out.append(f'<circle cx="{xx}" cy="{yb+20}" r="12" fill="#2B2B2B"/>')
# USB-C connectors with silk above
for lbl,xx in (('UART',bx0+110),('USB',bx1-110)):
    yc = by1-55
    out.append(f'<text x="{xx}" y="{yc-10}" text-anchor="middle" font-size="15" fill="{SILK}">{lbl}</text>')
    out.append(f'<rect x="{xx-45}" y="{yc}" width="90" height="62" rx="8" fill="#C9C9C9" stroke="#7A7A7A" stroke-width="1.5"/>')
    out.append(f'<rect x="{xx-30}" y="{yc+38}" width="60" height="16" rx="8" fill="#555"/>')
for side,rows in (('L',left),('R',right)):
    for i,row in enumerate(rows):
        y = top + i*RH
        cy = y + PH/2
        hx = bx0+16 if side=='L' else bx1-16
        out.append(f'<circle cx="{hx}" cy="{cy}" r="7" fill="#D4A017" stroke="#FFF" stroke-width="2"/>')
        out.append(f'<text x="{hx}" y="{cy+23}" font-size="11" fill="#FFFFFF" text-anchor="middle">{silk[side].get(i+1,"")}</text>')
        # leader line
        if side=='L':
            x = bx0-20-PW
            out.append(f'<line x1="{x+PW}" y1="{cy}" x2="{hx}" y2="{cy}" stroke="#555" stroke-width="1.5"/>')
            for lbl,cat in row:
                pill(x,y,lbl,cat); x -= PW+GAP
        else:
            x = bx1+20
            out.append(f'<line x1="{hx}" y1="{cy}" x2="{x}" y2="{cy}" stroke="#555" stroke-width="1.5"/>')
            for lbl,cat in row:
                pill(x,y,lbl,cat); x += PW+GAP
# legend
ly = top+22*RH+85
items=[('Power','pwr'),('GND','gnd'),('GPIO','gpio'),('RTC','rtc'),('Touch','touch'),('ADC','adc'),('UART','uart'),
       ('Clock out','clk'),('Strapping/Reset','strap'),('JTAG','jtag'),('SPI','spi'),('USB','usb'),('LED','led'),
       ('In use: octal PSRAM','psram')]
x=20
for name,cat in items:
    fill,txt,st=C[cat]; s=f' stroke="{st}" stroke-width="1.5"' if st else ''
    out.append(f'<rect x="{x}" y="{ly}" width="22" height="22" rx="4" fill="{fill}"{s}/>')
    out.append(f'<text x="{x+28}" y="{ly+17}" font-size="14" fill="#000">{name}</text>')
    x += 40 + len(name)*8.6
out.append('</svg>')
open(out_path,'w',encoding='utf-8',newline='\n').write('\n'.join(out))
