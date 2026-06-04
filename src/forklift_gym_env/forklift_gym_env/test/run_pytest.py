import sys

import pytest


def main(argv=None):
    # Run pytest tests
    if argv is None:
        argv = sys.argv[1:] or ["-m", "replay_buffer or forklift_env"]
    pytest.main(argv)


if __name__ == "__main__":
    main()
