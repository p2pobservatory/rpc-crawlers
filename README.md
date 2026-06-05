# Network Crawlers

This repository contains independent network crawlers and connectivity checkers for various protocols: **Avalanche**, **ICP**, **Near**, and **XRP**.

## Structure

Each protocol has its own directory containing:
*   `crawler.py`: Discovers nodes in the network.
*   `connectivity.py`: Checks connectivity of discovered nodes.
*   `aggregator.py` (Avalanche, Near): Aggregates daily discovery data.
*   `cleaning.py` (Avalanche): Cleans up old crawl data.
*   `requirements.txt`: Python dependencies for the specific component.

## Usage

You can run the components using the common `run.py` script.

### As a Script

Run from the `misc_cralwers` directory (or parent):

```bash
python3 misc_cralwers/run.py [protocol] [component] [args...]
```

Examples:

```bash
# Run Avalanche Crawler
python3 misc_cralwers/run.py avalanche crawler

# Run Near Connectivity Checker
python3 misc_cralwers/run.py near connectivity

# Run Avalanche Cleaning
python3 misc_cralwers/run.py avalanche cleaning ../data_new/
```

### As a Package

You can install this package in editable mode:

```bash
pip install -e misc_cralwers/
```

Then you can use the command line interface (if added to path):

```bash
misc-crawlers avalanche crawler
```

## Dependencies

Each subdirectory has a `requirements.txt`. You can install all dependencies via:

```bash
pip install -r misc_cralwers/avalanche/requirements.txt
pip install -r misc_cralwers/icp/requirements.txt
# ... etc
```

Or collectively if you are in a shared environment.
