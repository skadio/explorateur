#!/bin/bash

set -e

# Install the release tools with python -m pip install build twine
python -m build
python -m twine upload dist/* --verbose
