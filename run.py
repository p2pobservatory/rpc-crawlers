#!/usr/bin/env python3
import sys
import os
import subprocess
import argparse

PROTOCOLS = {
    'avalanche': ['crawler', 'connectivity', 'cleaning', 'aggregator'],
    'icp': ['crawler', 'connectivity'],
    'near': ['crawler', 'connectivity', 'aggregator'],
    'xrp': ['crawler', 'connectivity']
}

def main():
    parser = argparse.ArgumentParser(description="Run network crawlers and connectivity checkers.")
    parser.add_argument('protocol', choices=PROTOCOLS.keys(), help="The network protocol to run (e.g., avalanche, near)")
    parser.add_argument('component', help="The component to run (crawler, connectivity, cleaning, aggregator)")
    parser.add_argument('--args', nargs=argparse.REMAINDER, help="Additional arguments to pass to the script")

    args = parser.parse_args()

    protocol = args.protocol
    component = args.component

    if component not in PROTOCOLS[protocol]:
        print(f"Error: Component '{component}' not found for protocol '{protocol}'. Available components: {PROTOCOLS[protocol]}")
        sys.exit(1)

    script_path = os.path.join(os.path.dirname(__file__), protocol, f"{component}.py")

    if not os.path.exists(script_path):
        print(f"Error: Script not found at {script_path}")
        sys.exit(1)

    print(f"Running {protocol} {component}...")
    
    cmd = [sys.executable, script_path]
    if args.args:
        cmd.extend(args.args)

    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error occurred while running {protocol} {component}: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nInterrupted by user.")
        sys.exit(1)

if __name__ == "__main__":
    main()
