# TikTok Sticker App System Documentation

## Purpose

This project is a local Flask web app for collecting TikTok sticker/media files from an Android device, previewing them in a browser gallery, creating sticker packs, and adding stickers into those packs.

The current working pack flow is:

1. The user creates a sticker pack from the browser UI.
2. The backend creates a `StickerPack` row in PostgreSQL.
3. The backend creates a matching folder prefix in S3 under `packs/<pack_name>/`.
4. The user adds one or more local stickers to the active pack.
5. The backend uploads each sticker file to S3.
6. The backend saves a `Sticker` row linked to the pack, using the S3 URL as the sticker file reference.
7. The UI reloads packs from the backend and can display pack stickers from S3.

## High-Level Architecture

```text
Browser UI
  |
  | GET  /, /api/stickers, /api/packs, /serve/<path>, /convert
  | POST /api/packs/create, /api/packs/add-sticker
  | POST /api/adb/pair, /api/adb/connect, /api/adb/scan
  v
Flask app
  |
  | app.py
  | routes/stickers.py
  | routes/adb.py
  | routes/health.py
  v
Services
  |
  | services/sticker_service.py  -> scans local data folders
  | services/pack_service.py     -> creates packs, uploads stickers, writes metadata
  | services/db_service.py       -> reads pack/sticker metadata
  | services/s3_service.py       -> S3 folder creation and uploads
  | services/image_service.py    -> WebP animation checks and WhatsApp conversion
  | services/adb_service.py      -> ADB pairing, reconnect, TikTok cache import
  v
Storage
  |
  | Local files under data/
  | PostgreSQL tables: sticker_packs, stickers
  | S3 objects under packs/<pack_name>/
```

## Application Startup

`app.py` owns Flask setup.

Startup behavior:

1. Creates a Flask app.
2. Enables CORS globally.
3. Reads `DATABASE_URL` from `config.py`.
4. Configures Flask-SQLAlchemy.
5. Initializes the shared `db` object from `postgres_db/db.py`.
6. Registers these blueprints:
   - `stickers_bp`
   - `health_bp`
   - `adb_bp`
7. When run directly, calls `db.create_all()` inside an app context.
8. Runs on `127.0.0.1:5050` with debug mode enabled and the reloader disabled.

Main command:

```sh
python app.py
```

## Configuration

`config.py` loads environment variables with `python-dotenv`.

Important settings:

| Setting | Purpose |
| --- | --- |
| `DATABASE_URL` | PostgreSQL connection string for Flask-SQLAlchemy. |
| `BASE_DIR` | Project root. |
| `DATA_DIR` | Local sticker file root: `data/`. |
| `STATIC_DIR` | Static frontend assets: `static/`. |
| `TEMPLATE_DIR` | Flask templates: `templates/`. |

Sticker folders:

| Category | Folder |
| --- | --- |
| `animated_sticker` | `data/animated_sticker/` |
| `static_sticker` | `data/static_sticker/` |
| `png_asset` | `data/png_asset/` |
| `icon_or_preview` | `data/icon_or_preview/` |

Allowed local media extensions:

```text
.awebp, .webp, .png, .gif, .jpg, .jpeg
```

`services/s3_service.py` separately loads AWS/S3 settings from `.env`:

| Variable | Purpose |
| --- | --- |
| `AWS_ACCESS_KEY_ID` | AWS access key for S3 uploads. |
| `AWS_SECRET_ACCESS_KEY` | AWS secret key for S3 uploads. |
| `AWS_REGION` | S3 bucket region. |
| `S3_BUCKET` | Bucket used for sticker pack files. |

## Data Model

Models are defined in `postgres_db/models.py`.

### `StickerPack`

Database table: `sticker_packs`

| Column | Type | Purpose |
| --- | --- | --- |
| `id` | Integer primary key | Pack ID used by API calls. |
| `pack_name` | Text, required | Human-readable pack name and current S3 folder name. |
| `author` | Text | Optional author metadata. |
| `tray_icon` | Text | Optional tray icon metadata. |
| `created_at` | DateTime | Creation timestamp. |

Relationships:

- `StickerPack.stickers` returns the stickers in the pack.
- Deleting a pack cascades to its sticker rows through `cascade="all, delete-orphan"`.

### `Sticker`

Database table: `stickers`

| Column | Type | Purpose |
| --- | --- | --- |
| `id` | Integer primary key | Sticker row ID. |
| `pack_id` | Foreign key | Links to `sticker_packs.id`. |
| `sticker_file` | Text, required | S3 URL returned after upload. |
| `emoji` | Text | Optional emoji metadata. |
| `is_animated` | Boolean | Whether `webpinfo` detected WebP animation. |
| `created_at` | DateTime | Creation timestamp. |

## Backend Routes

### Page, Gallery, Conversion, and Packs

Defined in `routes/stickers.py`.

| Route | Method | Purpose |
| --- | --- | --- |
| `/` | GET | Renders `templates/index.html`. |
| `/api/stickers` | GET | Returns all local sticker files found under `data/`. |
| `/serve/<path:filepath>` | GET | Serves a local file from `data/` after safe path validation. |
| `/convert?path=<relative_path>` | GET | Converts static images to WhatsApp WebP format; animated WebP is sent as-is. |
| `/api/packs/create` | POST | Creates a pack in Postgres and creates an S3 folder prefix. |
| `/api/packs` | GET | Lists packs and their stickers from Postgres. |
| `/api/packs/add-sticker` | POST | Uploads a local sticker to S3 and adds a `Sticker` row to a pack. |

### ADB Routes

Defined in `routes/adb.py`.

| Route | Method | Purpose |
| --- | --- | --- |
| `/api/adb/pair` | POST | Runs `adb pair <ip>:<port>` with a pairing code. |
| `/api/adb/connect` | POST | Runs `adb connect <ip>:<port>`. |
| `/api/adb/scan` | POST | Scans recent files from TikTok's Android app data folder and imports new local files. |
| `/api/adb/live` | GET | Returns a simple server-sent event stream with fixed status messages. |

### Health Routes

Defined in `routes/health.py`.

| Route | Method | Purpose |
| --- | --- | --- |
| `/api/health` | GET | Returns `{ "status": "ok" }`. |
| `/test-db` | GET | Returns the number of `StickerPack` rows. |

## Pack API Details

### Create Pack

Request:

```http
POST /api/packs/create
Content-Type: application/json
```

```json
{
  "pack_name": "Funny Reactions",
  "author": "optional",
  "tray_icon": "optional"
}
```

Behavior:

1. Validates that `pack_name` exists.
2. Creates a `StickerPack` row.
3. Calls `create_pack_folder(pack_name)`.
4. Creates an empty S3 prefix at `packs/<pack_name>/`.
5. Returns the new pack ID and name.

Response:

```json
{
  "success": true,
  "pack_id": 1,
  "pack_name": "Funny Reactions"
}
```

### List Packs

Request:

```http
GET /api/packs
```

Response shape:

```json
{
  "success": true,
  "packs": [
    {
      "id": 1,
      "name": "Funny Reactions",
      "author": null,
      "tray_icon": null,
      "stickers": [
        {
          "id": 10,
          "url": "https://bucket.s3.amazonaws.com/packs/Funny Reactions/example.webp",
          "is_animated": false,
          "emoji": null
        }
      ],
      "created_at": "2026-05-22 10:15:00"
    }
  ]
}
```

### Add Sticker To Pack

Request:

```http
POST /api/packs/add-sticker
Content-Type: application/json
```

```json
{
  "pack_id": 1,
  "sticker_path": "static_sticker/example.webp",
  "emoji": "optional"
}
```

Behavior:

1. Looks up the `StickerPack` by `pack_id`.
2. Splits `sticker_path` into category and filename.
3. Resolves the local file from `STICKER_DIRS[category] / filename`.
4. Uploads the local file to S3 under `packs/<pack_name>/<filename>`.
5. Converts `.awebp` names to `.webp` for the S3 key/name.
6. Detects animation with `is_animated_webp(local_path)`.
7. Creates a `Sticker` row using the S3 URL in `sticker_file`.
8. Returns the saved sticker metadata.

Response:

```json
{
  "success": true,
  "pack_id": 1,
  "sticker": {
    "id": 10,
    "s3_key": "packs/Funny Reactions/example.webp",
    "url": "https://bucket.s3.amazonaws.com/packs/Funny Reactions/example.webp",
    "emoji": null,
    "is_animated": false
  }
}
```

## Local Sticker Library

`services/sticker_service.py` owns local sticker discovery.

`collect_stickers()`:

1. Loops over every configured folder in `STICKER_DIRS`.
2. Skips folders that do not exist.
3. Sorts files inside each folder.
4. Ignores files whose extension is not in `MEDIA_EXTS`.
5. Returns one object per file.

Example object:

```json
{
  "path": "static_sticker/example.webp",
  "type": "static_sticker",
  "name": "example.webp",
  "size_kb": 12.3,
  "is_compatible": true,
  "is_animated": false
}
```

## Safe File Serving

`utils/paths.py` contains `safe_data_path(relative_path)`.

This helper prevents path traversal for user-provided paths.

Flow:

1. Joins the requested relative path to `DATA_DIR`.
2. Resolves the absolute path.
3. Verifies the resolved path is still inside `DATA_DIR`.
4. Returns `None` if the path escapes `DATA_DIR`.

Routes that depend on this:

- `/serve/<path:filepath>`
- `/convert?path=<relative_path>`

## Image Handling

`services/image_service.py` handles animation detection, compatibility checks, and conversion.

### Animated WebP Detection

`is_animated_webp(path)`:

1. Runs `webpinfo <path>`.
2. Returns `True` if the output contains `Animation: 1`.
3. Returns `False` on any error.

This requires `webpinfo` to be installed on the machine.

### WhatsApp Compatibility Check

`is_whatsapp_compatible(path)`:

1. Opens the file with Pillow.
2. Returns `True` only when the image is exactly `512x512` and mode `RGBA`.
3. Returns `False` on errors.

### Static Conversion

`convert_to_whatsapp_webp(full_path)`:

1. If the file is animated WebP, sends the original file as `image/webp`.
2. Otherwise opens the image with Pillow.
3. Creates a transparent `512x512` RGBA canvas.
4. Scales the original image to fit inside the canvas without cropping.
5. Centers the resized image.
6. Saves the result to memory as WebP at quality `85`.
7. Sends it as `<original_stem>_whatsapp.webp`.

## ADB Import Flow

`services/adb_service.py` imports recent TikTok files from Android.

Hardcoded TikTok app path:

```text
/sdcard/Android/data/com.ss.android.ugc.trill
```

### Pairing

`adb_pair(ip, port, pair_code)`:

1. Runs `adb pair <ip>:<port>`.
2. Sends the pairing code through stdin.
3. Returns success, stdout, and stderr.

### Reconnect

`adb_connect(ip, port)`:

1. Runs `adb connect <ip>:<port>`.
2. Returns success, stdout, and stderr.

The browser stores `adb_ip` and `adb_port` in `localStorage` after successful pairing and tries to reconnect on startup.

### Recent Scan

`scan_recent_stickers()`:

1. Runs:

```sh
cd /sdcard/Android/data/com.ss.android.ugc.trill &&
find . -type f -mmin -2
```

2. Pulls each returned file with `adb pull`.
3. Uses the `file` command and `webpinfo` to detect the real extension.
4. Categorizes files into `animated_sticker`, `static_sticker`, `png_asset`, or `icon_or_preview`.
5. Skips files that already exist locally.
6. Returns counts and up to 20 imported records.

## Frontend Flow

Frontend entry point: `static/js/main.js`.

Startup:

1. Tries to reconnect to ADB using saved `localStorage` values.
2. Loads local stickers from `/api/stickers`.
3. Loads packs from `/api/packs`.
4. Renders the full sticker feed by default.

Main frontend modules:

| File | Responsibility |
| --- | --- |
| `static/js/api.js` | Small `fetch` wrappers for GET and POST. |
| `static/js/adb.js` | Pairing, reconnect, and scan polling. |
| `static/js/gallery.js` | Sticker grid, filtering, selection, full feed, pack feed. |
| `static/js/packs.js` | Pack loading, creation, active pack state, adding stickers. |
| `static/js/downloads.js` | WhatsApp conversion downloads. |
| `static/js/ui.js` | Toasts and HTML escaping helpers. |

Pack UI behavior:

- `selectedPackId` is the active destination pack for adding stickers.
- `viewingPackId` controls whether the gallery is showing a specific pack or the full feed.
- On first load, the UI defaults to the full feed even if packs exist.
- Creating a pack selects it and switches the gallery to that pack.
- Adding stickers refreshes packs from `/api/packs` so the UI shows the database/S3 state.
- If the pack backend is unavailable, `packs.js` falls back to `localStorage`, but backend mode is the working production path.

## S3 Storage

`services/s3_service.py` uses `boto3`.

S3 key pattern:

```text
packs/<pack_name>/<filename>
```

Examples:

```text
packs/Funny Reactions/
packs/Funny Reactions/example.webp
```

Important behavior:

- `create_pack_folder(pack_name)` creates an empty prefix object with key `packs/<pack_name>/`.
- `upload_sticker(pack_name, local_path)` uploads the local file.
- `.awebp` filenames are renamed to `.webp` in the S3 key.
- The app stores the public-style S3 URL in the database:

```text
https://<S3_BUCKET>.s3.amazonaws.com/<s3_key>
```

## Dependencies

Python package dependencies used by the current code include:

- `Flask`
- `Flask-Cors`
- `Flask-SQLAlchemy`
- `Pillow`
- `python-dotenv`
- `boto3`
- a PostgreSQL driver such as `psycopg2` or `psycopg2-binary`

External command line tools used by the app:

- `adb`
- `webpinfo`
- `file`

Note: `requirements.txt` currently lists only `Flask`, `Flask-Cors`, and `Pillow`, so it does not yet fully describe everything imported by the current code.

## Current Working User Journey

1. Start PostgreSQL and make sure `DATABASE_URL` is set.
2. Make sure AWS/S3 variables are set.
3. Start the Flask app with `python app.py`.
4. Open `http://127.0.0.1:5050`.
5. Pair or reconnect the Android device if importing from TikTok.
6. Start monitoring or manually scan through the current UI flow.
7. Confirm stickers appear in the full feed.
8. Create a pack from the Sticker Packs panel.
9. Add stickers one-by-one with `Add to Pack`, or select multiple and use `Add Selected to Pack`.
10. Click a pack to view the stickers that were uploaded to S3 and saved in Postgres.

## Known Implementation Notes

- Pack names are used directly in S3 keys. Renaming, slugging, or duplicate-name handling is not currently implemented.
- `/api/packs/add-sticker` assumes `sticker_path` has the shape `<category>/<filename>`.
- `pack_service.add_sticker_to_pack()` uses `STICKER_DIRS[category]`, so an unknown category will raise an error.
- S3 upload success is required before the sticker row is created.
- Pack sticker display uses S3 URLs, so the bucket/object permissions must allow the browser to read those objects.
- `webpinfo` failures are treated as “not animated.”
- `db.create_all()` creates tables at app startup when running `app.py` directly, but schema migrations are not currently managed.
