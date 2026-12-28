"""Run by a build tool from another directory; the module it imports is not this file."""
import sys
import pytest
from pytest import fixture

if __name__ == "__main__":
    sys.exit(pytest.main(["tests"]))  # ERROR~ this file has no main
    print(fixture)
