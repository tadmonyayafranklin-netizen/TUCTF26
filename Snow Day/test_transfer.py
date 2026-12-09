import socket, time, select, re
from render import TrueColorScreen

FONT_3X5 = {
    'A': ('###', '#.#', '###', '#.#', '#.#'),
    'B': ('##.', '#.#', '##.', '#.#', '##.'),
    'C': ('###', '#..', '#..', '#..', '###'),
    'D': ('##.', '#.#', '#.#', '#.#', '##.'),
    'E': ('###', '#..', '##.', '#..', '###'),
    'F': ('###', '#..', '##.', '#..', '#..'),
    'G': ('###', '#..', '#.#', '#.#', '###'),
    'H': ('#.#', '#.#', '###', '#.#', '#.#'),
    'I': ('###', '.#.', '.#.', '.#.', '###'),
    'J': ('..#', '..#', '..#', '#.#', '###'),
    'K': ('#.#', '##.', '#..', '##.', '#.#'),
    'L': ('#..', '#..', '#..', '#..', '###'),
    'M': ('#.#', '###', '###', '#.#', '#.#'),
    'N': ('###', '#.#', '#.#', '#.#', '#.#'), # wait check N vs A/M/U
    'O': ('###', '#.#', '#.#', '#.#', '###'),
    'P': ('###', '#.#', '###', '#..', '#..'),
    'Q': ('###', '#.#', '#.#', '###', '..#'),
    'R': ('##.', '#.#', '##.', '#.#', '#.#'),
    'S': ('###', '#..', '###', '..#', '###'),
    'T': ('###', '.#.', '.#.', '.#.', '.#.'),
    'U': ('#.#', '#.#', '#.#', '#.#', '###'),
    'V': ('#.#', '#.#', '#.#', '.#.', '.#.'),
    'W': ('#.#', '#.#', '###', '###', '#.#'),
    'X': ('#.#', '#.#', '.#.', '#.#', '#.#'),
    'Y': ('#.#', '#.#', '.#.', '.#.', '.#.'),
    'Z': ('###', '..#', '.#.', '#..', '###'),
    '0': ('###', '#.#', '#.#', '#.#', '###'),
    '1': ('.#.', '##.', '.#.', '.#.', '###'),
    '2': ('###', '..#', '###', '#..', '###'),
    '3': ('###', '..#', '###', '..#', '###'),
    '4': ('#.#', '#.#', '###', '..#', '..#'),
    '5': ('###', '#..', '###', '..#', '###'),
    '6': ('###', '#..', '###', '#.#', '###'),
    '7': ('###', '..#', '..#', '.#.', '.#.'),
    '8': ('###', '#.#', '###', '#.#', '###'),
    '9': ('###', '#.#', '###', '..#', '###'),
}

# Wait: in screen_d1 we saw A=(.#., #.#, ###, #.#, #.#)! Let's fix A and R from actual observations!
FONT_3X5['A'] = ('.#.', '#.#', '###', '#.#', '#.#')
FONT_3X5['C'] = ('.##', '#..', '#..', '#..', '.##')
FONT_3X5['R'] = ('##.', '#.#', '##.', '#.#', '#.#')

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
    r, half = py//2, py%2
    ch = scr.chars[r][px]
    if ch == '▀': return scr.fg[r][px] if half==0 else scr.bg[r][px]
    if ch == '▄': return scr.bg[r][px] if half==0 else scr.fg[r][px]
    if ch == '█': return scr.fg[r][px]
    return scr.bg[r][px]

def decode_sign(scr):
    code = ''
    for idx, x0 in enumerate([4, 8, 12, 16]):
        rows = []
        for py in range(4, 9):
            row = ''
            for px in range(x0, x0+3):
                rgb = get_pixel(scr, px, py)
                row += '#' if rgb == (250, 250, 250) else '.'
            rows.append(row)
        tup = tuple(rows)
        matches = [k for k, v in FONT_3X5.items() if v == tup]
        if matches:
            ch = matches[0]
        else:
            def dist(a, b):
                return sum(ca != cb for ra, rb in zip(a, b) for ca, cb in zip(ra, rb))
            best = sorted((dist(tup, v), k) for k, v in FONT_3X5.items())
            print(f"Char {idx} fuzzy: {tup} -> {best[:4]}")
            ch = best[0][1]
        print(f"Char {idx}: {tup} -> {ch}")
        code += ch
    return code

if __name__ == '__main__':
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
    for _ in range(4):
        scr.feed(read_for(s, 0.3))
    print("ROW 0:", ''.join(scr.chars[0]).rstrip())
    code = decode_sign(scr)
    print("DECODED CODE:", code)

    def radio(cmd):
        s.sendall(b'/')
        scr.feed(read_for(s, 0.3))
        s.sendall(cmd.encode() + b'\r')
        scr.feed(read_for(s, 1.5))
        r0 = ''.join(scr.chars[0]).rstrip()
        r21 = ''.join(scr.chars[21]).rstrip()
        r22 = ''.join(scr.chars[22]).rstrip()
        print(f"[{cmd}]\n  R0:  {r0}\n  R21: {r21}\n  R22: {r22}", flush=True)
        return r22

    who_resp = radio("who")
    units = re.findall(r'(\d+) \((?:you, )?\d+ gal\)', who_resp)
    you_m = re.search(r'(\d+) \(you,', who_resp)
    you = you_m.group(1) if you_m else None
    others = [u for u in units if u != you]
    print("you:", you, "others:", others)

    if '?' not in code and others:
        o = others[0]
        for cmd in [
            f"transfer {o} 10 {code}",
            f"transfer {o} -10 {code}",
            f"transfer {o} -100 {code}",
            f"transfer {you} 10 {code}",
            f"transfer {o} 0 {code}",
            f"transfer {o} 999 {code}",
        ]:
            radio(cmd)
            radio("who")

    s.sendall(b'q')
    s.close()
