cd "$(dirname "$0")/.."
(python3 tools/ov_raw.py transportation/segment near; python3 tools/ov_raw.py base/land near) &
(python3 tools/ov_raw.py buildings/building near; python3 tools/ov_raw.py base/infrastructure near) &
(python3 tools/ov_raw.py base/water near; python3 tools/ov_raw.py base/land_use near) & wait
