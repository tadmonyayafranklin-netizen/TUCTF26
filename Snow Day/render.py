import re, struct, zlib

class TrueColorScreen:
    def __init__(self, w=80, h=24):
        self.w = w
        self.h = h
        self.chars = [[' ']*w for _ in range(h)]
        self.fg = [[(255,255,255)]*w for _ in range(h)]
        self.bg = [[(0,0,0)]*w for _ in range(h)]
        self.cur_fg = (255,255,255)
        self.cur_bg = (0,0,0)
        self.r = 0
        self.c = 0

    def feed(self, data):
        s = data.decode('utf-8', errors='replace')
        i = 0
        while i < len(s):
            ch = s[i]
            if ch == '\x1b':
                if i+1 < len(s) and s[i+1] == '[':
                    j = i+2
                    while j < len(s) and s[j] in '0123456789;?':
                        j += 1
                    if j < len(s):
                        self.csi(s[i+2:j], s[j])
                        i = j + 1
                        continue
                i += 1
            elif ch == '\r':
                self.c = 0
                i += 1
            elif ch == '\n':
                self.r = min(self.h-1, self.r+1)
                i += 1
            elif ch >= ' ':
                if 0 <= self.r < self.h and 0 <= self.c < self.w:
                    self.chars[self.r][self.c] = ch
                    self.fg[self.r][self.c] = self.cur_fg
                    self.bg[self.r][self.c] = self.cur_bg
                self.c += 1
                if self.c >= self.w:
                    self.c = self.w - 1
                i += 1
            else:
                i += 1

    def csi(self, params, cmd):
        if cmd in ('H', 'f'):
            parts = params.split(';') if params else ['1','1']
            r = int(parts[0]) if parts[0] else 1
            c = int(parts[1]) if len(parts)>1 and parts[1] else 1
            self.r = max(0, min(self.h-1, r-1))
            self.c = max(0, min(self.w-1, c-1))
        elif cmd == 'J':
            if params in ('2', ''):
                self.chars = [[' ']*self.w for _ in range(self.h)]
                self.fg = [[(255,255,255)]*self.w for _ in range(self.h)]
                self.bg = [[(0,0,0)]*self.w for _ in range(self.h)]
        elif cmd == 'K':
            for col in range(self.c, self.w):
                self.chars[self.r][col] = ' '
                self.fg[self.r][col] = self.cur_fg
                self.bg[self.r][col] = self.cur_bg
        elif cmd == 'm':
            if not params:
                self.cur_fg = (255,255,255)
                self.cur_bg = (0,0,0)
                return
            nums = [int(x) if x else 0 for x in params.split(';')]
            k = 0
            while k < len(nums):
                n = nums[k]
                if n == 0:
                    self.cur_fg = (255,255,255)
                    self.cur_bg = (0,0,0)
                    k += 1
                elif n == 38 and k+4 < len(nums) and nums[k+1] == 2:
                    self.cur_fg = (nums[k+2], nums[k+3], nums[k+4])
                    k += 5
                elif n == 48 and k+4 < len(nums) and nums[k+1] == 2:
                    self.cur_bg = (nums[k+2], nums[k+3], nums[k+4])
                    k += 5
                else:
                    k += 1

    def to_pixel_png(self, out_path, scale=8):
        # Rows 1..20 (0-indexed 1..20) have half-block pixels (40 rows x 80 cols)
        # Or render all 24 rows as 48 pixel rows (using bg for spaces/text)
        pw = self.w * scale
        ph = self.h * 2 * scale
        raw_rows = []
        for r in range(self.h):
            for half in range(2):
                row_bytes = bytearray([0])
                for c in range(self.w):
                    ch = self.chars[r][c]
                    if ch == '▀':
                        rgb = self.fg[r][c] if half == 0 else self.bg[r][c]
                    elif ch == '▄':
                        rgb = self.bg[r][c] if half == 0 else self.fg[r][c]
                    elif ch == '█':
                        rgb = self.fg[r][c]
                    else:
                        rgb = self.bg[r][c]
                    row_bytes.extend(bytes(rgb) * scale)
                for _ in range(scale):
                    raw_rows.append(bytes(row_bytes))
        raw = b''.join(raw_rows)
        def chunk(tag, data):
            return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
        ihdr = struct.pack('>IIBBBBB', pw, ph, 8, 2, 0, 0, 0)
        png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b'')
        open(out_path, 'wb').write(png)

    def dump_text(self):
        return '\n'.join(''.join(row) for row in self.chars)

if __name__ == '__main__':
    scr = TrueColorScreen()
    for name in ['d1', 'd2', 'd3']:
        data = open(f'raw_{name}.bin', 'rb').read()
        scr.feed(data)
        scr.to_pixel_png(f'screen_{name}.png', scale=8)
        print(f'=== {name} ===')
        print(scr.dump_text())
