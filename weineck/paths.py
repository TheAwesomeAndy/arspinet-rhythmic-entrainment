"""Filesystem locations used by the analysis scripts.

The defaults reproduce the layout the committed results were produced with: the data directory and the
checkout that holds the external reservoir file are siblings of this repository,

    <parent>/arspinet-rhythmic-entrainment/     this repository (REPO)
    <parent>/data_local/weineck2022/            Weineck, Wen & Henry (2022) raw EEG (OSF y5xhs)
    <parent>/data_local/nmedt/                  NMED-T cleaned song files (Stanford Digital Repository)
    <parent>/dissoAdventureExperiments/chapter5Experiments/experiment_zero.py   ARSPI-Net LIF reservoir

Two environment variables move them without editing any script:

    ARSPINET_DATA_DIR       directory that holds weineck2022/ and nmedt/   (default <parent>/data_local)
    ARSPINET_RESERVOIR_DIR  directory that holds experiment_zero.py        (default as above)

Neither the data nor the reservoir file is part of this repository (docs/REPRODUCIBILITY.md). Nothing here
is read by the numerical code: the module only builds path strings.
"""
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PARENT = os.path.dirname(REPO)
DATA_DIR = os.environ.get('ARSPINET_DATA_DIR', os.path.join(_PARENT, 'data_local'))
WEINECK_DATA = os.path.join(DATA_DIR, 'weineck2022')
NMEDT_DATA = os.path.join(DATA_DIR, 'nmedt')
RESERVOIR_DIR = os.environ.get('ARSPINET_RESERVOIR_DIR', os.path.join(_PARENT, 'dissoAdventureExperiments', 'chapter5Experiments'))
RESULTS = os.path.join(REPO, 'weineck', 'results')
DOCS = os.path.join(REPO, 'docs')
