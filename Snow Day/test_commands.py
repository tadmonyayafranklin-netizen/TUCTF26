import socket, time, select
from render import TrueColorScreen

def read_for(s, duration=1.0):
    end = time.time() + duration
    buf = b''
    while True:
        rem = end - time.time()
        if rem <= 0:
            break
        r, _, _ = select.select([s], [], [], rem)
        if not r:
            break
        chunk = s.recv(65536)
        if not chunk:
            break
        buf += chunk
    return buf

def get_pixel(scr, px, py):
    r = py // 2
    half = py % 2
    ch = scr.chars[r][px]
    if ch == '▀':
        return scr.fg[r][px] if half == 0 else scr.bg[r][px]
    elif ch == '▄':
        return scr.bg[r][px] if half == 0 else scr.fg[r][px]
    elif ch == '█':
        return scr.fg[r][px]
    return scr.bg[r][px]

def dump_yard_sign(scr):
    # From screen_d1.png, green sign is around cols 2..19, pixel rows 3..8 (char rows 1..4)
    lines = []
    for py in range(2, 10):
        row = ''
        for px in range(1, 21):
            rgb = get_pixel(scr, px, py)
            # white-ish vs green-ish
            if sum(rgb) > 600:
                row += '#'
            else:
                row += '.'
        lines.append(row)
    return '\n'.join(lines)

s = None
for attempt in range(5):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(10)
        s.connect(('159.89.218.245', 30009))
        break
    except Exception as e:
        print("connect err:", e, flush=True)
        s.close()
        time.sleep(5)

scr = TrueColorScreen()
_ = read_for(s, 1.0)
s.sendall(b'1')
d = read_for(s, 1.5)
scr.feed(d)
print("ROW 0:", ''.join(scr.chars[0]).rstrip())
print("SIGN:")
print(dump_yard_sign(scr))

for cmd in ["who", "status", "weather", "transfer", "transfer 1 10 AAAA"]:
    s.sendall(b'/')
    scr.feed(read_for(s, 0.3))
    s.sendall(cmd.encode() + b'\r')
    d = read_for(s, 1.5)
    scr.feed(d)
    print(f"CMD '{cmd}':")
    print("  21:", ''.join(scr.chars[21]).rstrip())
    print("  22:", ''.join(scr.chars[22]).rstrip())

s.sendall(b'q')
s.close()
