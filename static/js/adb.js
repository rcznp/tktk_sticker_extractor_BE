import { apiPost } from "./api.js";

import { showToast } from "./ui.js";

import { loadStickers } from "./gallery.js";


let monitorInterval = null;

let isScanning = false;


// ======================================================
// CHECK ADB STATUS
// ======================================================

export async function checkAdbStatus() {

    try {

        const response =
            await fetch(
                "/api/adb/status"
            );

        const data =
            await response.json();

        const statusEl =
            document.getElementById(
                "connection-status"
            );

        // ==========================================
        // CONNECTED
        // ==========================================

        if (data.connected) {

            statusEl.innerHTML =
                "🟢 Connected";

            console.log(
                "ADB DEVICE:",
                data.device
            );

            return true;
        }

        // ==========================================
        // NOT CONNECTED
        // ==========================================

        statusEl.innerHTML =
            "🟡 Not Connected";

        return false;

    } catch (error) {

        console.error(error);

        return false;
    }
}


// ======================================================
// PAIR DEVICE
// ======================================================

export async function pairDevice() {

    try {

        const ip =
            document.getElementById("ip").value;

        const pairPort =
            document.getElementById("pair-port").value;

        const pairCode =
            document.getElementById("pair-code").value;

        if (!ip || !pairPort || !pairCode) {

            showToast(
                "Missing IP, pair port, or pair code"
            );

            return;
        }

        const data =
            await apiPost(
                "/api/adb/pair",
                {
                    ip,
                    pair_port: pairPort,
                    pair_code: pairCode,
                }
            );

        const statusEl =
            document.getElementById(
                "connection-status"
            );

        if (data.success) {

            localStorage.setItem(
                "adb_ip",
                ip
            );

            statusEl.innerHTML =
                "🟢 Paired";

            if (data.connect_port) {

                document.getElementById("port").value =
                    data.connect_port;

                localStorage.setItem(
                    "adb_port",
                    data.connect_port
                );
            }

            showToast(
                "ADB paired"
            );

        } else {

            statusEl.innerHTML =
                "🔴 Pair failed";

            showToast(
                data.stderr ||
                data.stdout ||
                "ADB pair failed"
            );
        }

    } catch (error) {

        console.error(error);

        showToast(
            error.message
        );
    }
}


// ======================================================
// CONNECT DEVICE
// ======================================================

export async function connectDevice() {

    try {

        const ip =
            document.getElementById("ip").value;

        const port =
            document.getElementById("port").value;

        if (!ip) {

            showToast(
                "Missing IP"
            );

            return;
        }

        const data =
            await apiPost(
                "/api/adb/connect",
                {
                    ip,
                    port: port || null,
                }
            );

        const statusEl =
            document.getElementById(
                "connection-status"
            );

        // ==========================================
        // SUCCESS
        // ==========================================

        if (data.success) {

            localStorage.setItem(
                "adb_ip",
                ip
            );

            localStorage.setItem(
                "adb_port",
                data.port || port
            );

            if (data.port) {

                document.getElementById("port").value =
                    data.port;
            }

            statusEl.innerHTML =
                "🟢 Connected";

            showToast(
                "ADB connected"
            );

        } else {

            statusEl.innerHTML =
                "🔴 Failed";

            showToast(
                data.stderr ||
                data.stdout ||
                "ADB connect failed"
            );
        }

    } catch (error) {

        console.error(error);

        showToast(
            error.message
        );
    }
}


// ======================================================
// TRY RECONNECT
// ======================================================

export async function tryReconnect() {

    const ip =
        localStorage.getItem(
            "adb_ip"
        );

    const port =
        localStorage.getItem(
            "adb_port"
        );

    if (!ip) {

        console.log(
            "NO SAVED DEVICE"
        );

        return false;
    }

    try {

        const data =
            await apiPost(
                "/api/adb/connect",
                {
                    ip,
                    port: port || null,
                }
            );

        const statusEl =
            document.getElementById(
                "connection-status"
            );

        if (data.success) {

            if (data.port) {

                localStorage.setItem(
                    "adb_port",
                    data.port
                );
            }

            statusEl.innerHTML =
                "🟢 Reconnected";

            showToast(
                "ADB reconnected"
            );

            return true;

        } else {

            statusEl.innerHTML =
                "🟡 Not Connected";

            console.log(
                "Reconnect failed"
            );

            return false;
        }

    } catch (error) {

        console.error(error);

        return false;
    }
}


// ======================================================
// START MONITORING
// ======================================================

export async function startMonitoring() {

    // ==========================================
    // CHECK CONNECTION FIRST
    // ==========================================

    const connected =
        await checkAdbStatus();

    if (!connected) {

        showToast(
            "No ADB device connected"
        );

        return;
    }

    // ==========================================
    // CLEANUP OLD INTERVAL
    // ==========================================

    if (monitorInterval !== null) {

        clearInterval(
            monitorInterval
        );

        monitorInterval = null;
    }

    showToast(
        "Started monitoring TikTok cache"
    );

    monitorInterval = setInterval(
        scanStickers,
        3000,
    );

    console.log(
        "MONITOR STARTED:",
        monitorInterval
    );
}


// ======================================================
// STOP MONITORING
// ======================================================

export function stopMonitoring() {

    console.log(
        "STOPPING:",
        monitorInterval
    );

    if (monitorInterval === null) {

        showToast(
            "Monitor not running"
        );

        return;
    }

    clearInterval(
        monitorInterval
    );

    monitorInterval = null;

    showToast(
        "Stopped monitoring"
    );

    console.log(
        "MONITOR STOPPED"
    );
}


// ======================================================
// SCAN
// ======================================================

async function scanStickers() {

    // ==========================================
    // PREVENT OVERLAP
    // ==========================================

    if (isScanning) {

        console.log(
            "SCAN SKIPPED"
        );

        return;
    }

    isScanning = true;

    try {

        const data =
            await apiPost(
                "/api/adb/scan",
                {}
            );

        // ==========================================
        // IMPORTED NEW STICKERS
        // ==========================================

        if (data.new_count > 0) {

            showToast(
                `Imported ${data.new_count} new stickers`
            );

            await loadStickers();
        }

        console.log(data);

    } catch (error) {

        console.error(error);

    } finally {

        isScanning = false;
    }
}
