#!/usr/bin/env python3
import socket, time, sys

s = socket.socket(); s.settimeout(8)
s.connect(("chal.tuctf.com", 30004))

def rd(w=0.4):
    time.sleep(w); out=b''; s.settimeout(1.2)
    try:
        while True:
            d=s.recv(65536)
            if not d: break
            out+=d
    except: pass
    return out.decode(errors='replace')

def cmd(c,w=0.4):
    s.send((c+'\n').encode()); return rd(w)

rd(0.8)
cmd('listen diag')

def read_did(req, did):
    cmd(f'send {req}#021003',0.2)
    cmd('wait 20',0.15)
    out = cmd(f'send {req}#0322{did}', 0.25)
    out += cmd('wait 50', 0.3)
    for i in range(6):
        fc = cmd(f'send {req}#3000000000000000', 0.15)
        w = cmd('wait 50', 0.25)
        out += fc + w
        if '7E' not in (fc+w):
            break
    # collect response bytes
    lines=[l for l in out.splitlines() if ' 7E' in l and '[8]' in l]
    if not lines: return None
    frames=[l.split('[')[1].strip('] ').strip() for l in lines]
    return lines

ECUS=[('7E0','7E8'),('7E1','7E9'),('7E2','7EA'),('7E3','7EB')]
DIDS=['F186','F187','F188','F189','F18A','F18B','F18C','F18D','F18E','F18F',
      'F190','F191','F192','F193','F194','F195','F196','F197','F198','F199','F19A','F19B','F19C','F19D','F19E','F19F',
      'F1A0','F1A1','F1A2','F1A3','F1A4','F1A5','F1A6','F1A7','F1A8','F1A9','F1AA','F1AB','F1AC','F1AD','F1AE','F1AF',
      'F1B0','F1B1','F1B2','F1B3','F1C0','F1C1','F1D0','F1E0','F1F0']
for req,resp in ECUS:
    print("===== ECU", req, "=====")
    for did in DIDS:
        lines = read_did(req, did)
        if lines:
            # ignore negative responses 7F
            pos=[l for l in lines if ' 7F ' not in l]
            txt=' | '.join(l.strip() for l in pos)
            if txt and ('62' in txt):
                print(did, txt[:200])
s.close()
