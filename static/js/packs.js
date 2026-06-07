import {
    apiGet,
    apiPost,
} from "./api.js";

import {
    showToast,
    escapeHtml,
} from "./ui.js";

const LOCAL_STORAGE_KEY = "local_sticker_packs";

let packs = [];
let selectedPackId = null;
let backendAvailable = true;
let viewingPackId = null;

export async function loadPacks() {

    try {

        const response =
            await apiGet("/api/packs");

        packs = response.packs || [];

        backendAvailable = true;

    } catch (error) {

        console.warn(
            "Pack backend not ready. Using localStorage fallback.",
            error,
        );

        backendAvailable = false;

        packs = loadLocalPacks();
    }

    if (
        packs.length > 0
        && selectedPackId === null
    ) {

        selectedPackId =
            String(packs[0].id);
    }

    // IMPORTANT:
    // On page load, default view should be Full Feed.
    // selectedPackId is only the active pack for adding.
    viewingPackId = null;

    renderPacks();
}


// ======================================================
// CREATE PACK
// ======================================================

export async function createPackFromInput() {

    const input =
        document.getElementById("new-pack-name");

    const name =
        input.value.trim();

    if (!name) {

        showToast("Enter a pack name");

        return;
    }

    let newPack;

    if (backendAvailable) {

        try {

            const result =
                await apiPost(
                    "/api/packs/create",
                    {
                        pack_name: name,
                    },
                );

            newPack = {
                id: result.pack_id,
                name: result.pack_name,
                stickers: [],
            };

            packs.push(newPack);

        } catch (error) {

            console.error(error);

            showToast(error.message);

            return;
        }

    } else {

        newPack = {
            id: makePackId(name),
            name,
            stickers: [],
        };

        packs.push(newPack);

        saveLocalPacks();
    }

    selectedPackId = String(newPack.id);
    viewingPackId = String(newPack.id);

    input.value = "";

    renderPacks();

    showToast(
        `Created pack: ${newPack.name}`
    );
}


// ======================================================
// SELECT PACK
// ======================================================
export function setSelectedPack(packId) {

    selectedPackId =
        String(packId);

    viewingPackId =
        String(packId);

    renderPacks();

    const pack =
        getSelectedPack();

    window.dispatchEvent(
        new CustomEvent(
            "pack:selected",
            {
                detail: {
                    pack,
                },
            },
        ),
    );
}
export function clearPackView() {

    viewingPackId = null;

    renderPacks();
}

export function getSelectedPack() {

    if (packs.length === 0) {
        return null;
    }

    return (
        packs.find(
            (pack) => String(pack.id) === String(selectedPackId)
        )
        || packs[0]
    );
}



// ======================================================
// ADD STICKERS
// ======================================================

export async function addStickerToSelectedPack(stickerPath) {

    return addStickersToSelectedPack([
        stickerPath,
    ]);
}


export async function addStickersToSelectedPack(
    stickerPaths
) {

    if (
        !stickerPaths
        || stickerPaths.length === 0
    ) {

        showToast(
            "No stickers selected"
        );

        return;
    }

    const pack =
        getSelectedPack();

    if (!pack) {

        showToast(
            "No active pack"
        );

        return;
    }

    if (
        backendAvailable
        && !pack.id
        ) {

        showToast(
            "Please create a backend pack first"
        );

        return;
    }

    if (backendAvailable) {

        try {

            // --------------------------------------
            // Upload stickers
            // --------------------------------------

            for (const stickerPath of stickerPaths) {

                await apiPost(
                    "/api/packs/add-sticker",
                    {
                        pack_id: Number(pack.id),
                        sticker_path: stickerPath,
                    },
                );
            }

            // --------------------------------------
            // REFRESH FROM BACKEND
            // --------------------------------------

            const response =
                await apiGet("/api/packs");

            packs =
                response.packs || [];

            // --------------------------------------
            // Restore selected pack
            // --------------------------------------

            const updatedPack =
                packs.find(
                    (p) => String(p.id) === String(pack.id)
                );

            if (updatedPack) {

                selectedPackId =
                    String(updatedPack.id);
            }

        } catch (error) {

            console.error(error);

            showToast(
                error.message
            );

            return;
        }

    } else {

        // --------------------------------------
        // local fallback mode
        // --------------------------------------

        const existing =
            new Set(pack.stickers || []);

        stickerPaths.forEach((path) => {
            existing.add(path);
        });

        pack.stickers =
            Array.from(existing);

        saveLocalPacks();
    }

    renderPacks();

    const refreshedPack =
        getSelectedPack();

    if (viewingPackId !== null) {

        window.dispatchEvent(
            new CustomEvent(
                "pack:selected",
                {
                    detail: {
                        pack: refreshedPack,
                    },
                },
            ),
        );
    }

    showToast(
        `Added ${stickerPaths.length} sticker(s)`
    );
}


// ======================================================
// RENDER PACKS
// ======================================================

function renderPacks() {

    renderPackSelect();

    renderPackList();

    renderSelectedPackInfo();
}


function renderPackSelect() {

    const select =
        document.getElementById("pack-select");

    if (!select) {
        return;
    }

    select.innerHTML = "";
    const placeholder =
    document.createElement("option");

    placeholder.value = "";
    placeholder.textContent =
        "Choose pack to view...";

    placeholder.disabled = true;
    placeholder.selected = viewingPackId === null;

    select.appendChild(placeholder);

    packs.forEach((pack) => {

        const option =
            document.createElement("option");

        option.value = pack.id;

        option.textContent =
            `${pack.name} (${getPackCount(pack)})`;

        if (String(pack.id) === String(viewingPackId)) {
            option.selected = true;
        }

        select.appendChild(option);
    });
}


function renderPackList() {

    const list =
        document.getElementById("pack-list");

    if (!list) {
        return;
    }

    list.innerHTML = "";

    packs.forEach((pack) => {

        const item =
            document.createElement("div");

        item.className =
            String(pack.id) === String(viewingPackId)
                ? "pack-item active"
                : "pack-item";

        item.innerHTML = `
            <strong>${escapeHtml(pack.name)}</strong>
            <span>${getPackCount(pack)} stickers</span>
        `;

        item.addEventListener(
            "click",
            () => {
                setSelectedPack(pack.id);
            },
        );

        list.appendChild(item);
    });
}


function renderSelectedPackInfo() {

    const info =
        document.getElementById("selected-pack-info");

    if (!info) {
        return;
    }

    const pack =
        getSelectedPack();

    if (!pack) {

        info.textContent =
            "No active pack";

        return;
    }

    const mode =
        backendAvailable
            ? "backend"
            : "local only";

    if (viewingPackId === null) {

    info.textContent =
        `Viewing: Full Feed | Active pack for adding: ${pack.name} — ${getPackCount(pack)} stickers (${mode})`;

        return;
    }

    info.textContent =
        `Viewing pack: ${pack.name} — ${getPackCount(pack)} stickers (${mode})`;
}


// ======================================================
// LOCAL FALLBACK
// ======================================================

function loadLocalPacks() {

    const raw =
        localStorage.getItem(
            LOCAL_STORAGE_KEY
        );

    if (!raw) {
        return [];
    }

    try {

        return JSON.parse(raw);

    } catch {

        return [];
    }
}


function saveLocalPacks() {

    localStorage.setItem(
        LOCAL_STORAGE_KEY,
        JSON.stringify(packs),
    );
}

// ======================================================
// HELPERS
// ======================================================

function getPackCount(pack) {

    return (
        pack.stickers
            ? pack.stickers.length
            : 0
    );
}


function makePackId(name) {

    const cleanName =
        name
            .toLowerCase()
            .trim()
            .replace(/[^a-z0-9]+/g, "_")
            .replace(/^_+|_+$/g, "");

    return `${cleanName}_${Date.now()}`;
}
export function isStickerInSelectedPack(sticker) {

    const pack =
        getSelectedPack();

    if (
        !pack
        || !pack.stickers
        || !sticker
        || !sticker.hash
    ) {
        return false;
    }

    return pack.stickers.some((packSticker) => {
        return packSticker.hash === sticker.hash;
    });
}
export async function removeStickerFromSelectedPack(sticker) {

    const pack =
        getSelectedPack();

    if (
        !pack
        || !pack.id
    ) {
        showToast("No active pack");
        return;
    }

    if (
        !sticker
        || !sticker.hash
    ) {
        showToast("Missing sticker hash");
        return;
    }

    try {

        await apiPost(
            "/api/packs/remove-sticker",
            {
                pack_id: Number(pack.id),
                sticker_hash: sticker.hash,
            },
        );

        const response =
            await apiGet("/api/packs");

        packs =
            response.packs || [];

        selectedPackId =
            String(pack.id);

        renderPacks();

        showToast("Removed sticker from pack");

    } catch (error) {

        console.error(error);

        showToast(
            error.message || "Failed to remove sticker"
        );
    }
}