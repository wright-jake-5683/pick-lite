"""What the model may do: look at a recording, or at a running robot. Nothing in here can move or change anything."""

import json
import os
from itertools import pairwise
from pathlib import Path

import rosbag2_py
from rclpy.serialization import deserialize_message
from rosidl_runtime_py import message_to_ordereddict
from rosidl_runtime_py.utilities import get_message

BAGS = Path(__file__).parent.parent / os.environ.get('PICK_CASES', 'cases')
MAY_READ = ['/wrist/image', '/parts', '/arm/command', '/arm/pose', '/rosout']  # the allow list
LONGEST = 3000  # characters in one answer


def _short(value):
    """Long lists become their length, long numbers get three digits."""
    if isinstance(value, dict):
        return {k: _short(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return f'{len(value)} values' if len(value) > 10 else [_short(v) for v in value]
    return round(value, 3) if isinstance(value, float) else value


def _cut(text):
    return text if len(text) <= LONGEST else text[:LONGEST] + '\n… cut off. Ask for a shorter piece.'


def _read(recording, only=None):
    """Yields (topic, seconds since the start, message)."""
    folder = (BAGS / recording).resolve()
    if folder.parent != BAGS.resolve() or not folder.is_dir():
        raise ValueError(f'There is no recording "{recording}".')
    reader = rosbag2_py.SequentialReader()
    reader.open(rosbag2_py.StorageOptions(uri=str(folder), storage_id='mcap'), rosbag2_py.ConverterOptions('', ''))
    types = {t.name: t.type for t in reader.get_all_topics_and_types() if t.name in MAY_READ}
    if only and only not in types:
        raise ValueError(f'There is no topic "{only}" here. There are: {", ".join(types)}.')
    start = None
    while reader.has_next():
        topic, raw, when = reader.read_next()
        start = when if start is None else start
        if topic in types and only in (None, topic):
            yield topic, (when - start) / 1e9, deserialize_message(raw, get_message(types[topic]))


def _age(message, t):
    """How old a message was when it arrived, or None if it has no time stamp."""
    if not hasattr(message, 'header'):
        return None
    return t - message.header.stamp.sec - message.header.stamp.nanosec / 1e9


def list_topics(recording: str) -> str:
    """Lists the topics of a recording: how many messages, first and last one in seconds, what's unusual. Start here."""
    seen, ages = {}, {}
    for topic, t, message in _read(recording):
        seen.setdefault(topic, []).append(t)
        ages.setdefault(topic, []).append(_age(message, t))
    end = max(times[-1] for times in seen.values())
    lines = [f'The recording is {end:.1f} s long.', f'{"topic":<14}{"messages":>9}{"first":>8}{"last":>8}']
    for topic in MAY_READ:
        times = seen.get(topic)
        if not times:
            lines.append(f'{topic:<14}{0:>9}  never sent')
            continue
        line = f'{topic:<14}{len(times):>9}{times[0]:>7.1f}s{times[-1]:>7.1f}s'
        gap = max((b - a for a, b in pairwise(times)), default=0)
        if topic != '/rosout' and end - times[-1] > 1:
            line += f'  SILENT for the last {end - times[-1]:.1f} s'
        elif topic != '/rosout' and gap > 1:
            line += f'  has a gap of {gap:.1f} s'
        late = [(t, age) for t, age in zip(times, ages[topic], strict=True) if age and age > 0.1]
        if late:
            line += f'  OLD: from {late[0][0]:.1f} s on, messages are {late[-1][1]:.2f} s old when they arrive'
        lines.append(line)
    return '\n'.join(lines)


def read_messages(recording: str, topic: str, start: float = 0.0, count: int = 5) -> str:
    """Shows up to 10 messages of a topic, from `start` (seconds) on, evenly spread until the end of the recording."""
    found = [(t, m) for _, t, m in _read(recording, topic) if t >= start]
    if not found:
        return f'No messages on {topic} after {start} s.'
    count = max(1, min(count, 10, len(found)))
    picked = [found[round(i * (len(found) - 1) / max(count - 1, 1))] for i in range(count)]
    lines = []
    for t, message in picked:
        content, age = _short(message_to_ordereddict(message)), _age(message, t)
        content.pop('header', None)
        lines.append(f'{t:.2f} s{"" if age is None else f" (stamped {age:.2f} s earlier)"}: {json.dumps(content)}')
    return _cut('\n'.join(lines))


def search_log(recording: str, words: str = '') -> str:
    """Shows what the nodes wrote to the log, with time and level. Without `words`, all of it. Usually it's short."""
    levels = {10: 'DEBUG', 20: 'INFO', 30: 'WARN', 40: 'ERROR', 50: 'FATAL'}
    lines = [f'{t:.2f} s {levels.get(m.level, m.level)} {m.name}: {m.msg}' for _, t, m in _read(recording, '/rosout')]
    hits = [line for line in lines if words.lower() in line.lower()]
    if hits:
        return _cut('\n'.join(hits))
    return _cut(f'Nothing contains "{words}". The whole log:\n' + '\n'.join(lines))


def look_live(topic: str, seconds: float = 2.0) -> str:
    """Listens to a topic of the robot that's running now, for at most 5 seconds. Can't send anything."""
    import time

    import rclpy
    from rclpy.qos import qos_profile_sensor_data

    if topic not in MAY_READ:
        raise ValueError(f'{topic} is not on the list. Allowed: {", ".join(MAY_READ)}.')
    if not rclpy.ok():
        rclpy.init()
    node = rclpy.create_node('pick_harness_looks')
    try:
        until, types = time.monotonic() + 3, {}
        while time.monotonic() < until and topic not in types:
            rclpy.spin_once(node, timeout_sec=0.1)
            types = dict(node.get_topic_names_and_types())
        if topic not in types:
            return f'Nobody is publishing {topic}.'
        got = []
        node.create_subscription(get_message(types[topic][0]), topic, got.append, qos_profile_sensor_data)
        seconds = max(0.5, min(seconds, 5.0))
        until = time.monotonic() + seconds
        while time.monotonic() < until:
            rclpy.spin_once(node, timeout_sec=0.1)
        if not got:
            return f'{topic} exists, but nothing arrived in {seconds:g} s.'
        last = json.dumps(_short(message_to_ordereddict(got[-1])))
        return _cut(f'{len(got)} messages in {seconds:g} s. The last one: {last}')
    finally:
        node.destroy_node()


ALL = [list_topics, read_messages, search_log, look_live]
