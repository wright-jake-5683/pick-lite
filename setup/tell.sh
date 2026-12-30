#!/usr/bin/env bash
# For GitHub's machines: runs a command, and if it fails, puts the end of its output on the page of the run.
set -o pipefail
"$@" 2>&1 | tee /tmp/output.txt && exit 0
text=$(grep -vE '^\s*$' /tmp/output.txt | tail -n 45 | cut -c1-300 | sed 's/%/%25/g' | awk '{printf "%s%%0A", $0}')
echo "::error title=The end of the output::$text"
exit 1
