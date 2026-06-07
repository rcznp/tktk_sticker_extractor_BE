import {
    checkAdbStatus,
    pairDevice,
    connectDevice,
    startMonitoring,
    stopMonitoring,
    tryReconnect,
} from "./adb.js";

import {
    loadStickers,
    selectVisibleStickers,
    deselectVisibleStickers,
    getSelectedStickerPaths,
    showFullFeed,
    showPackStickers,
    filterType,
} from "./gallery.js";

import {
    loadPacks,
    createPackFromInput,
    setSelectedPack,
    addStickersToSelectedPack,
    getSelectedPack,
    clearPackView,
} from "./packs.js";

import {
    showToast,
} from "./ui.js";


// ======================================================
// STARTUP
// ======================================================
async function bootstrap() {

    // ==========================================
    // CHECK EXISTING CONNECTION
    // ==========================================

    const alreadyConnected =
        await checkAdbStatus();

    // ==========================================
    // TRY RECONNECT
    // ==========================================

    if (!alreadyConnected) {

        try {

            await tryReconnect();

        } catch (error) {

            console.warn(
                "Reconnect failed",
                error,
            );
        }
    }

    // ==========================================
    // LOAD PACKS
    // ==========================================

    try {

        await loadPacks();

    } catch (error) {

        console.error(
            "Failed to load packs",
            error,
        );

        showToast(
            "Failed to load packs"
        );
    }

    // ==========================================
    // LOAD STICKERS
    // ==========================================

    try {

        await loadStickers();

    } catch (error) {

        console.error(
            "Failed to load stickers",
            error,
        );

        showToast(
            "Failed to load stickers"
        );
    }
}

await bootstrap();

document.getElementById("ip").value =
    localStorage.getItem("adb_ip") || "";

document.getElementById("port").value =
    localStorage.getItem("adb_port") || "";

window.addEventListener(
    "pack:selected",
    (event) => {

        const pack =
            event.detail.pack;

        showPackStickers(pack);
    },
);
// ======================================================
// ADB
// ======================================================
document
    .getElementById("pair-btn")
    ?.addEventListener(
        "click",
        async () => {

            try {

                await pairDevice();

            } catch (error) {

                console.error(error);

                showToast(
                    "Pairing failed"
                );
            }
        },
    );

document
    .getElementById("connect-btn")
    ?.addEventListener(
        "click",
        async () => {

            try {

                await connectDevice();

            } catch (error) {

                console.error(error);

                showToast(
                    "Connection failed"
                );
            }
        },
    );
document
    .getElementById("start-monitor-btn")
    ?.addEventListener(
        "click",
        async () => {

            try {

                await startMonitoring();

            } catch (error) {

                console.error(error);

                showToast(
                    "Failed to start monitoring"
                );
            }
        },
    );


document
    .getElementById("stop-monitor-btn")
    ?.addEventListener(
        "click",
        async () => {

            try {

                await stopMonitoring();

            } catch (error) {

                console.error(error);

                showToast(
                    "Failed to stop monitoring"
                );
            }
        },
    );


// ======================================================
// PACKS
// ======================================================

document
    .getElementById("create-pack-btn")
    ?.addEventListener(
        "click",
        async () => {

            try {

                await createPackFromInput();

            } catch (error) {

                console.error(error);

                showToast(
                    "Failed to create pack"
                );
            }
        },
    );


document
    .getElementById("new-pack-name")
    ?.addEventListener(
        "keydown",
        async (event) => {

            if (event.key !== "Enter") {
                return;
            }

            try {

                await createPackFromInput();

            } catch (error) {

                console.error(error);

                showToast(
                    "Failed to create pack"
                );
            }
        },
    );


document
    .getElementById("pack-select")
    ?.addEventListener(
        "change",
        (event) => {

            setSelectedPack(
                event.target.value
            );
        },
    );


// ======================================================
// SELECT / DESELECT
// ======================================================

document
    .getElementById("select-visible-btn")
    ?.addEventListener(
        "click",
        selectVisibleStickers,
    );


document
    .getElementById("deselect-visible-btn")
    ?.addEventListener(
        "click",
        deselectVisibleStickers,
    );


// ======================================================
// ADD SELECTED TO PACK
// ======================================================

document
    .getElementById("add-selected-btn")
    ?.addEventListener(
        "click",
        async () => {

            try {

                const selectedPaths =
                    getSelectedStickerPaths();

                if (
                    !selectedPaths
                    || selectedPaths.length === 0
                ) {

                    showToast(
                        "No stickers selected"
                    );

                    return;
                }

                const currentPack =
                    getSelectedPack();

                if (
                    !currentPack
                    || !currentPack.id
                ) {

                    showToast(
                        "Please create a backend pack first"
                    );

                    return;
                }

                await addStickersToSelectedPack(
                    selectedPaths
                );

                showToast(
                    `Added ${selectedPaths.length} stickers`
                );

            } catch (error) {

                console.error(error);

                showToast(
                    "Failed to add stickers"
                );
            }
        },
    );


// ======================================================
// VIEW FULL FEED
// ======================================================

document
    .getElementById("view-feed-btn")
    ?.addEventListener(
        "click",
        () => {

            clearPackView();

            showFullFeed();
        },
    );

// ======================================================
// FILTER BUTTONS
// ======================================================

document
    .querySelectorAll("[data-filter]")
    .forEach((button) => {

        button.addEventListener(
            "click",
            () => {

                const type =
                    button.dataset.filter;

                filterType(type);
            },
        );
    });
