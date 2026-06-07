from flask import Blueprint, jsonify, request

from services.adb_service import (
    scan_recent_stickers,
    adb_pair,
    adb_connect,
    adb_devices,
    adb_find_connect_port,
)

adb_bp = Blueprint("adb", __name__)


# ==========================================================
# ADB STATUS
# ==========================================================

@adb_bp.route("/api/adb/status")
def adb_status():

    devices = adb_devices()

    connected = False
    target = None

    for line in devices.get("stdout", "").splitlines():

        if "\tdevice" in line:

            connected = True
            target = line.split()[0]
            break

    return jsonify({
        "success": devices.get("success", False),
        "connected": connected,
        "device": target,
        "stdout": devices.get("stdout", ""),
        "stderr": devices.get("stderr", ""),
    })


# ==========================================================
# PAIR DEVICE
# ==========================================================

@adb_bp.route(
    "/api/adb/pair",
    methods=["POST"]
)
def pair_device():

    data = request.json or {}

    ip = data.get("ip")
    pair_port = data.get("pair_port") or data.get("port")
    pair_code = data.get("pair_code")

    if not all([ip, pair_port, pair_code]):

        return jsonify({
            "success": False,
            "error": "missing required fields"
        }), 400

    result = adb_pair(
        ip,
        pair_port,
        pair_code,
    )

    connect_port = adb_find_connect_port(ip)

    if connect_port:
        result["connect_port"] = connect_port

    return jsonify(result)


# ==========================================================
# CONNECT DEVICE
# ==========================================================

@adb_bp.route(
    "/api/adb/connect",
    methods=["POST"]
)
def connect_device():

    data = request.json or {}

    ip = data.get("ip")
    port = data.get("port")

    if not ip:

        return jsonify({
            "success": False,
            "error": "missing required fields"
        }), 400

    result = adb_connect(
        ip,
        port,
    )

    return jsonify(result)


# ==========================================================
# SCAN STICKERS
# ==========================================================

@adb_bp.route(
    "/api/adb/scan",
    methods=["POST"]
)
def scan_stickers():

    result = scan_recent_stickers()

    return jsonify(result)
