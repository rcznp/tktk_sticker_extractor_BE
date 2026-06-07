import { showToast } from "./ui.js";

import {
    getAllStickers,
} from "./gallery.js";


// ======================================================
// SINGLE DOWNLOAD
// ======================================================

export async function downloadForWhatsApp(
    imagePath,
    originalName,
) {

    try {

        showToast(
            "Converting for WhatsApp..."
        );

        const response = await fetch(
            `/convert?path=${encodeURIComponent(imagePath)}`
        );

        // ==============================================
        // ERROR
        // ==============================================

        if (!response.ok) {

            let errorMessage =
                "Conversion failed";

            try {

                const error =
                    await response.json();

                errorMessage =
                    error.error || errorMessage;

            } catch {

                errorMessage =
                    `HTTP ${response.status}`;
            }

            throw new Error(errorMessage);
        }

        // ==============================================
        // DOWNLOAD
        // ==============================================

        const blob =
            await response.blob();

        triggerDownload(
            blob,
            `${stripExtension(originalName)}_whatsapp.webp`,
        );

        showToast(
            "Sticker downloaded"
        );

    } catch (error) {

        console.error(error);

        showToast(
            error.message
        );
    }
}


// ======================================================
// BATCH DOWNLOAD
// ======================================================

export async function downloadAllForWhatsApp() {

    const stickers =
        getAllStickers();

    if (stickers.length === 0) {

        showToast(
            "No stickers loaded"
        );

        return;
    }

    let downloaded = 0;
    let failed = 0;

    showToast(
        `Processing ${stickers.length} stickers...`
    );

    for (let i = 0; i < stickers.length; i++) {

        const sticker =
            stickers[i];

        try {

            const response =
                await fetch(
                    `/convert?path=${encodeURIComponent(sticker.path)}`
                );

            if (!response.ok) {

                failed += 1;
                continue;
            }

            const blob =
                await response.blob();

            triggerDownload(
                blob,
                `${stripExtension(sticker.name)}_whatsapp.webp`,
            );

            downloaded += 1;

            // ==========================================
            // PROGRESS
            // ==========================================

            if (
                (i + 1) % 5 === 0
                || i === stickers.length - 1
            ) {

                showToast(
                    `Downloaded ${downloaded}/${stickers.length}`
                );
            }

            // ==========================================
            // SMALL DELAY
            // ==========================================

            await sleep(400);

        } catch (error) {

            console.error(error);

            failed += 1;
        }
    }

    // ==============================================
    // FINAL MESSAGE
    // ==============================================

    let finalMessage =
        `Downloaded ${downloaded} stickers`;

    if (failed > 0) {

        finalMessage +=
            ` (${failed} failed)`;
    }

    showToast(finalMessage);
}


// ======================================================
// DOWNLOAD HELPER
// ======================================================

function triggerDownload(blob, filename) {

    const downloadUrl =
        URL.createObjectURL(blob);

    const link =
        document.createElement("a");

    link.href = downloadUrl;

    link.download = filename;

    link.click();

    URL.revokeObjectURL(downloadUrl);
}


// ======================================================
// HELPERS
// ======================================================

function stripExtension(filename) {

    return filename.replace(
        /\.[^/.]+$/,
        "",
    );
}


function sleep(ms) {

    return new Promise(
        (resolve) => setTimeout(resolve, ms)
    );
}