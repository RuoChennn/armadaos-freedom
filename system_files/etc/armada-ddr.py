import os
import re
import select
import time

stats = os.fdopen(3, 'r')
last = {}
while select.select([0], [], [], 5)[0]:
    try:
        if not os.read(0, 1):
            break
    except ConnectionError:
        break
    stats.seek(0)
    now = {int(freq): int(ticks) for freq, ticks in re.findall(
        r'DDR Freq ([0-9]+)Mhz:.*?Duration [(]ticks[)]:([0-9]+)', stats.read(), re.I)}
    mhz = -1
    if last.keys() == now.keys():
        delta = {f: now[f] - last[f] for f in now}
        total = sum(delta.values())
        if total and min(delta.values()) >= 0:
            mhz = round(sum(f * d for f, d in delta.items()) / total)
    try:
        os.write(1, (str(mhz) + chr(10)).encode())
    except ConnectionError:
        break
    last = now
    time.sleep(0.4)
