"""The yardstick: the same job without a language model. A helper that isn't better than this isn't needed."""

import re

from pick_harness.report import Report


async def by_rule(recording, run_tool):
    async def tool(name, **arguments):
        return (await run_tool(name, {'recording': recording, **arguments}))[0]

    for line in (await tool('list_topics')).splitlines():
        if line.startswith('/wrist/image') and 'SILENT' in line:
            return Report(suspect='camera_stops', second=float(line.split()[3].rstrip('s')), evidence=line)
    for words, suspect in (
        ('arm stopped', 'arm_disabled'),
        ('refused', 'wrong_unit'),
        ('nothing to pick', 'too_dark'),
    ):
        log = await tool('search_log', words=words)
        if not log.startswith('Nothing'):
            return Report(suspect=suspect, second=float(log.split()[0]), evidence=log.splitlines()[0])
    pictures = await tool('read_messages', topic='/wrist/image', start=0, count=10)
    for second, age in re.findall(r'^([\d.]+) s \(stamped ([\d.]+) s', pictures, re.M):
        if float(age) > 0.1:
            return Report(suspect='late_pictures', second=float(second), evidence=f'{age} s old at {second} s')
    return Report(suspect='healthy', second=0, evidence='none of the five checks found anything')
