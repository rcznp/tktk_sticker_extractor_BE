import { apiGet } from "./api.js";

import {
    escapeHtml,
    showToast,
} from "./ui.js";

import {
    addStickerToSelectedPack,
    isStickerInSelectedPack,
    removeStickerFromSelectedPack,
} from "./packs.js";


let allStickers = [];
let selectedStickerPaths = new Set();
function switchToPackMode() {

    const fullControls =
        document.getElementById(
            "full-feed-controls"
        );

    const packControls =
        document.getElementById(
            "pack-feed-controls"
        );

    if (fullControls) {
        fullControls.style.display = "none";
    }

    if (packControls) {
        packControls.style.display = "flex";
    }
}


function switchToFullFeedMode() {

    const fullControls =
        document.getElementById(
            "full-feed-controls"
        );

    const packControls =
        document.getElementById(
            "pack-feed-controls"
        );

    if (fullControls) {
        fullControls.style.display = "flex";
    }

    if (packControls) {
        packControls.style.display = "none";
    }
}

// ======================================================
// LOAD STICKERS
// ======================================================

export async function loadStickers() {

    try {

        allStickers =
            await apiGet("/api/stickers");

        displayStickers(allStickers);
        switchToFullFeedMode();

        document.getElementById(
            "folderInfo"
        ).textContent =
            `${allStickers.length} stickers found`;

    } catch (error) {

        console.error(error);

        showToast(
            "Failed to load stickers"
        );

        document.getElementById(
            "gallery-grid"
        ).innerHTML = `
            <div class="loading">
                Failed to load stickers
            </div>
        `;
    }
}


// ======================================================
// DISPLAY
// ======================================================

function displayStickers(stickers) {

    const grid =
        document.getElementById(
            "gallery-grid"
        );

    grid.innerHTML = "";

    if (stickers.length === 0) {

        grid.innerHTML = `
            <div class="loading">

                No stickers found.

                <br><br>

                Add stickers into:

                <br><br>

                data/static_sticker/
                <br>
                data/animated_sticker/
                <br>
                data/png_asset/
                <br>
                data/icon_or_preview/

            </div>
        `;

        return;
    }

    stickers.forEach((sticker) => {

        const card =
            document.createElement("div");

        card.className = "card";

        card.dataset.type =
            sticker.type;

        card.dataset.path =
            sticker.path;

        card.dataset.name =
            sticker.name;

        const animatedBadge =
            sticker.is_animated
                ? `<span class="badge animated">Animated</span>`
                : "";

        const compatBadge =
            sticker.is_compatible
                ? `<span class="badge compatible">WA Ready</span>`
                : "";

        const alreadyInPack = isStickerInSelectedPack(sticker);

        const checked =
            (
                selectedStickerPaths.has(sticker.path)
                || alreadyInPack
            )
                ? "checked"
                : "";

        card.innerHTML = `
            <div class="select-row">
                <label>
                    <input
                        type="checkbox"
                        class="sticker-checkbox"
                        ${checked}
                    >
                    Select
                </label>
            </div>

            <div class="media-wrap">

                <img
                    src="/serve/${encodeURI(sticker.path)}"
                    loading="lazy"
                    alt="${escapeHtml(sticker.name)}"
                >

            </div>

            <div class="meta">

                <div
                    class="name"
                    title="${escapeHtml(sticker.name)}"
                >
                    ${escapeHtml(sticker.name)}
                </div>

                <div class="type">
                    ${escapeHtml(sticker.type)}
                </div>

                <div class="size">
                    ${sticker.size_kb} KB
                </div>

                <div class="badges">
                    ${animatedBadge}
                    ${compatBadge}
                </div>

                <button class="download-btn">
                    Add to Pack
                </button>

            </div>
        `;

        const img =
            card.querySelector("img");

        img.onerror = () => {
            console.log("FAILED IMAGE:", img.src);
        };

        const checkbox =
            card.querySelector(
                ".sticker-checkbox"
            );

        checkbox.addEventListener(
                "change",
                async () => {

                    if (checkbox.checked) {

                        selectedStickerPaths.add(
                            sticker.path
                        );

                        const alreadyInPack =
                            isStickerInSelectedPack(sticker);

                        if (!alreadyInPack) {

                            await addStickerToSelectedPack(
                                sticker.path
                            );
                        }

                    } else {

                        selectedStickerPaths.delete(
                            sticker.path
                        );

                        const alreadyInPack =
                            isStickerInSelectedPack(sticker);

                        if (alreadyInPack) {

                            await removeStickerFromSelectedPack(
                                sticker
                            );
                        }
                    }

                    syncCheckboxes();
                },
            );

        card
        .querySelector(".download-btn")
        .addEventListener(
            "click",
            async () => {

                await addStickerToSelectedPack(
                    sticker.path
                );

                selectedStickerPaths.add(
                    sticker.path
                );

                syncCheckboxes();
            },
        );

        grid.appendChild(card);
    });
}


// ======================================================
// FILTER
// ======================================================

export function filterType(type) {

    const cards =
        document.querySelectorAll(".card");

    let visibleCount = 0;

    cards.forEach((card) => {

        if (
            type === "all"
            || card.dataset.type === type
        ) {

            card.style.display = "";

            visibleCount += 1;

        } else {

            card.style.display = "none";
        }
    });

    showToast(
        `Showing ${visibleCount} stickers`
    );
}

// ======================================================
// SELECT VISIBLE
// ======================================================

export function selectVisibleStickers() {

    const visibleCards =
        getVisibleCards();

    visibleCards.forEach((card) => {

        selectedStickerPaths.add(
            card.dataset.path
        );
    });

    syncCheckboxes();

    showToast(
        `Selected ${visibleCards.length} visible stickers`
    );
}


// ======================================================
// DESELECT VISIBLE
// ======================================================

export function deselectVisibleStickers() {

    const visibleCards =
        getVisibleCards();

    visibleCards.forEach((card) => {

        selectedStickerPaths.delete(
            card.dataset.path
        );
    });

    syncCheckboxes();

    showToast(
        `Deselected ${visibleCards.length} visible stickers`
    );
}


// ======================================================
// GET SELECTED
// ======================================================

export function getSelectedStickerPaths() {

    return Array.from(
        selectedStickerPaths
    );
}


// ======================================================
// ACCESSOR
// ======================================================

export function getAllStickers() {

    return allStickers;
}


// ======================================================
// HELPERS
// ======================================================

function syncCheckboxes() {

    const cards =
        document.querySelectorAll(".card");

    cards.forEach((card) => {

        const checkbox =
            card.querySelector(
                ".sticker-checkbox"
            );

        if (!checkbox) {
            return;
        }

        checkbox.checked =
            selectedStickerPaths.has(
                card.dataset.path
            );
    });
}
function getVisibleCards() {

    return Array.from(
        document.querySelectorAll(".card")
    ).filter((card) => {

        return card.style.display !== "none";
    });
}
// ======================================================
// SHOW PACK STICKERS
// ======================================================

export function showPackStickers(pack) {

    if (!pack) {
        return;
    }
    switchToPackMode();

    console.log("PACK:", pack);
    console.log("STICKERS:", pack.stickers);

    const grid =
        document.getElementById(
            "gallery-grid"
        );

    grid.innerHTML = "";

    // --------------------------------------
    // Normalize sticker objects
    // --------------------------------------

    const stickers =
        (pack.stickers || [])
            .map((sticker) => {

                // old broken format
                if (typeof sticker === "string") {

                    return {
                        url: sticker,
                        is_animated:
                            sticker.endsWith(".webp"),
                    };
                }

                // already normalized
                return sticker;
            });

    if (stickers.length === 0) {

        grid.innerHTML = `
            <div class="loading">
                No stickers in this pack.
            </div>
        `;

        document.getElementById(
            "folderInfo"
        ).textContent =
            `Showing pack: ${pack.name} — 0 stickers`;

        return;
    }

    stickers.forEach((sticker) => {

        // --------------------------------------
        // Skip invalid stickers
        // --------------------------------------

        if (
            !sticker
            || !sticker.url
        ) {

            console.error(
                "Invalid sticker object:",
                sticker
            );

            return;
        }

        const card =
            document.createElement("div");

        card.className = "card";

        const animatedBadge =
            sticker.is_animated
                ? `<span class="badge animated">Animated</span>`
                : "";

        card.innerHTML = `
            <div class="media-wrap">

                <img
                    src="${sticker.url}"
                    loading="lazy"
                    alt="Sticker"
                >

            </div>

            <div class="meta">

                <div class="name">
                    Pack Sticker
                </div>

                <div class="badges">
                    ${animatedBadge}
                </div>

            </div>
        `;

        const img =
            card.querySelector("img");

        img.onerror = () => {

            console.error(
                "FAILED PACK IMAGE:",
                sticker.url
            );
        };

        grid.appendChild(card);
    });

    document.getElementById(
        "folderInfo"
    ).textContent =
        `Showing pack: ${pack.name} — ${stickers.length} stickers`;
}
export function showFullFeed() {
    switchToFullFeedMode();
    displayStickers(allStickers);

    document.getElementById(
        "folderInfo"
    ).textContent =
        `${allStickers.length} stickers found`;

    showToast(
        "Showing full feed"
    );
}