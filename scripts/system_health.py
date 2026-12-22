#!/usr/bin/env python3
"""Report Linux CPU, memory, disk and process usage; exit 1 on alerts."""
import argparse
import os
from pathlib import Path
import shutil
import time


def cpu_sample():
    values = [int(x) for x in Path('/proc/stat').read_text().splitlines()[0].split()[1:]]
    return sum(values[:8]), values[3] + values[4]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cpu', type=float, default=80, help='CPU alert percentage')
    parser.add_argument('--memory', type=float, default=80, help='memory alert percentage')
    parser.add_argument('--disk', type=float, default=80, help='disk alert percentage')
    parser.add_argument('--processes', type=int, default=1000, help='process count alert threshold')
    parser.add_argument('--path', default='/', help='filesystem to inspect')
    args = parser.parse_args()
    try:
        total1, idle1 = cpu_sample()
        time.sleep(1)
        total2, idle2 = cpu_sample()
        cpu = 100 * (1 - (idle2 - idle1) / (total2 - total1))
        mem = {}
        for line in Path('/proc/meminfo').read_text().splitlines():
            key, value = line.split(':', 1)
            mem[key] = int(value.split()[0])
        memory = 100 * (1 - mem['MemAvailable'] / mem['MemTotal'])
        disk = shutil.disk_usage(args.path)
        processes = sum(name.isdigit() for name in os.listdir('/proc'))
        readings = [('CPU', cpu, args.cpu, '%'), ('Memory', memory, args.memory, '%'),
                    ('Disk', 100 * disk.used / disk.total, args.disk, '%'),
                    ('Processes', processes, args.processes, '')]
        alerts = 0
        for name, value, threshold, unit in readings:
            alert = value > threshold
            alerts += alert
            print(f"{'ALERT' if alert else 'OK'}: {name}: {value:.1f}{unit} (threshold {threshold}{unit})")
        return int(bool(alerts))
    except (OSError, KeyError, ValueError, ZeroDivisionError) as exc:
        print(f'ERROR: unable to collect system health: {exc}')
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
