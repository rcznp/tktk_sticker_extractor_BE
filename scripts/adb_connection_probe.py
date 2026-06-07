import argparse
import json
from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from services import adb_client


def build_parser():
    parser = argparse.ArgumentParser(
        description="Probe Android wireless ADB pairing and connection."
    )

    parser.add_argument("--ip", help="Android device IP address")
    parser.add_argument("--pair-port", help="Wireless debugging pairing port")
    parser.add_argument("--pair-code", help="Wireless debugging pairing code")
    parser.add_argument("--connect-port", help="Wireless debugging connect port")
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print machine-readable JSON only",
    )

    return parser


def print_step(title, result):
    print(f"\n== {title} ==")

    command = result.get("command")

    if command:
        print("command:", " ".join(command))

    print("success:", result.get("success"))

    if result.get("returncode") is not None:
        print("returncode:", result.get("returncode"))

    if result.get("stdout"):
        print("stdout:")
        print(result["stdout"].rstrip())

    if result.get("stderr"):
        print("stderr:")
        print(result["stderr"].rstrip())


def main():
    args = build_parser().parse_args()

    report = {
        "adb_path": adb_client.resolve_adb_path(),
        "version": adb_client.adb_version(),
        "devices_before": adb_client.adb_devices(long=True),
        "mdns": adb_client.adb_mdns_services(),
        "pair": None,
        "connect": None,
        "devices_after": None,
    }

    if args.ip and args.pair_port and args.pair_code:
        report["pair"] = adb_client.adb_pair(
            args.ip,
            args.pair_port,
            args.pair_code,
        )

    connect_port = args.connect_port

    if args.ip and not connect_port:
        discovered_port, discover_result = adb_client.find_connect_port(args.ip)
        report["discover_connect_port"] = {
            "port": discovered_port,
            "result": discover_result,
        }
        connect_port = discovered_port

    if args.ip and connect_port:
        report["connect"] = adb_client.adb_connect(
            args.ip,
            connect_port,
        )

    report["devices_after"] = adb_client.adb_devices(long=True)

    if args.json:
        print(json.dumps(report, indent=2))
        return

    print("ADB path:", report["adb_path"])
    print_step("ADB version", report["version"])
    print_step("Devices before", report["devices_before"])
    print_step("mDNS services", report["mdns"])

    if report["pair"]:
        print_step("Pair", report["pair"])

    if report.get("discover_connect_port"):
        port = report["discover_connect_port"]["port"]
        print("\n== Discover connect port ==")
        print("port:", port or "not found")

    if report["connect"]:
        print_step("Connect", report["connect"])

    print_step("Devices after", report["devices_after"])


if __name__ == "__main__":
    main()
