"""Given to sandbox.sh: looks at what's possible inside."""

import os
import urllib.request


def attempt(what):
    try:
        what()
        return 'yes'
    except OSError as e:
        reason = getattr(e, 'reason', e)
        return f'no ({getattr(reason, "strerror", None) or reason})'


print('reads the recordings:', attempt(lambda: os.listdir('/cases')))
print('reaches the network: ', attempt(lambda: urllib.request.urlopen('http://1.1.1.1', timeout=5)))
print('writes a file:       ', attempt(lambda: open('/cases/new.txt', 'w')))
print('knows our keys:      ', 'yes' if any('KEY' in k or 'TOKEN' in k for k in os.environ) else 'no')
