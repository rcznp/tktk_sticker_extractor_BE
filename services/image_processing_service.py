from pathlib import Path
import subprocess
import shutil
import uuid
import os


TEMP_DIR = Path("temp_processed")

TEMP_DIR.mkdir(exist_ok=True)

print(f"[INIT] TEMP_DIR = {TEMP_DIR.resolve()}")
def debug_identify_file(input_path):

    input_path = Path(input_path)

    print("\n================ IDENTIFY FILE =================")
    print(f"[FILE] {input_path}")
    print(f"[ABSOLUTE PATH] {input_path.resolve()}")

    cmd = [
        "magick",
        "identify",
        str(input_path)
    ]

    run_command(cmd)

# ==========================================================
# RUN COMMAND
# ==========================================================

def run_command(cmd):

    print("\n==================================================")
    print("[RUNNING COMMAND]")
    print(" ".join(cmd))
    print("==================================================")

    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True
    )

    print(f"[RETURN CODE] {result.returncode}")

    if result.stdout:
        print("\n[STDOUT]")
        print(result.stdout)

    if result.stderr:
        print("\n[STDERR]")
        print(result.stderr)

    if result.returncode != 0:

        raise RuntimeError(
            f"\n[COMMAND FAILED]\n"
            f"{' '.join(cmd)}\n\n"
            f"{result.stderr}"
        )

    print("[COMMAND SUCCESS]")

    return result


# ==========================================================
# CREATE TEMP PATH
# ==========================================================

def temp_file(suffix):

    file_path = TEMP_DIR / f"{uuid.uuid4()}{suffix}"

    print(f"[TEMP FILE CREATED] {file_path}")

    return file_path


# ==========================================================
# STATIC WEBP PROCESS
# ==========================================================

def process_static_sticker(input_path):

    print("\n================ STATIC STICKER =================")

    input_path = Path(input_path)

    print(f"[INPUT PATH] {input_path}")
    print(f"[ABSOLUTE PATH] {input_path.resolve()}")

    if not input_path.exists():

        raise FileNotFoundError(
            f"Input file does not exist:\n{input_path}"
        )

    print(f"[INPUT SIZE] {input_path.stat().st_size / 1024:.2f} KB")

    output_path = temp_file(".webp")

    cmd = [
        "magick",
        str(input_path),

        "-resize", "512x512",

        "-background", "none",
        "-gravity", "center",
        "-extent", "512x512",

        "-quality", "75",

        str(output_path)
    ]

    run_command(cmd)

    if not output_path.exists():

        raise RuntimeError(
            f"Output file was not created:\n{output_path}"
        )

    print(f"[OUTPUT CREATED] {output_path}")
    print(f"[OUTPUT SIZE] {output_path.stat().st_size / 1024:.2f} KB")

    return output_path

# ==========================================================
# VALIDATE WEBP DIMENSIONS
# ==========================================================

def validate_webp_dimensions(input_path, expected_width, expected_height):

    print("\n================ VALIDATE DIMENSIONS =================")

    input_path = Path(input_path)

    cmd = [
        "magick",
        "identify",
        "-format",
        "%w %h",
        str(input_path) + "[0]"
    ]

    result = run_command(cmd)

    output = result.stdout.strip()

    print(f"[IDENTIFY OUTPUT] {output}")

    parts = output.split()

    if len(parts) < 2:

        raise RuntimeError(
            f"Could not read image dimensions for {input_path}. Output: {output}"
        )

    width = int(parts[0])
    height = int(parts[1])

    print(f"[WIDTH] {width}")
    print(f"[HEIGHT] {height}")

    if width != expected_width or height != expected_height:

        raise RuntimeError(
            f"Invalid sticker dimensions: {width}x{height}. "
            f"Expected {expected_width}x{expected_height}. "
            f"File: {input_path}"
        )

    print("[DIMENSION VALIDATION SUCCESS]")
# ==========================================================
# ANIMATED WEBP PROCESS
# ==========================================================

def process_animated_sticker(input_path):

    print("\n=============== ANIMATED STICKER ================")

    input_path = Path(input_path)

    print(f"[INPUT PATH] {input_path}")
    print(f"[ABSOLUTE PATH] {input_path.resolve()}")

    if not input_path.exists():

        raise FileNotFoundError(
            f"Input file does not exist:\n{input_path}"
        )

    print(f"[INPUT SIZE] {input_path.stat().st_size / 1024:.2f} KB")

    max_size_kb = 490

    attempts = [
    {
        "quality": "50",
        "size": "512x512",
        "delay": "8"
    },
    {
        "quality": "40",
        "size": "512x512",
        "delay": "10"
    },
    {
        "quality": "35",
        "size": "420x420",
        "delay": "12"
    },
    {
        "quality": "30",
        "size": "384x384",
        "delay": "14"
    },
    {
        "quality": "25",
        "size": "320x320",
        "delay": "16"
    },
    {
        "quality": "20",
        "size": "256x256",
        "delay": "18"
    }
]

    last_output_path = None
    last_size_kb = None

    for index, attempt in enumerate(attempts, start=1):

        output_path = temp_file(".webp")

        print("\n[ANIMATED COMPRESSION ATTEMPT]")
        print(f"[ATTEMPT] {index}/{len(attempts)}")
        print(f"[QUALITY] {attempt['quality']}")
        print(f"[OUTPUT PATH] {output_path}")

        cmd = [
            "magick",
            str(input_path),

            "-coalesce",

            "-resize", "512x512",

            "-background", "none",
            "-gravity", "center",
            "-extent", "512x512",

            "-strip",

            "-quality", attempt["quality"],

            str(output_path)
        ]

        run_command(cmd)

        if not output_path.exists():

            print("[FAILED] Output file was not created")
            continue

        size_kb = output_path.stat().st_size / 1024

        print(f"[OUTPUT CREATED] {output_path}")
        print(f"[OUTPUT SIZE] {size_kb:.2f} KB")

        validate_webp_dimensions(output_path, expected_width=512, expected_height=512)

        last_output_path = output_path
        last_size_kb = size_kb

        if size_kb <= max_size_kb:

            print("[ANIMATED STICKER SUCCESS]")
            print(f"[FINAL OUTPUT] {output_path}")
            print(f"[FINAL SIZE] {size_kb:.2f} KB")

            return output_path

        print("[TOO LARGE] Retrying with stronger compression...")

    raise RuntimeError(
        f"Animated sticker still too large after compression attempts. "
        f"Last size: {last_size_kb:.2f} KB, file: {last_output_path}"
    )

# ==========================================================
# GENERATE TRAY ICON
# ==========================================================

def generate_tray_icon(input_path):

    print("\n================= TRAY ICON =================")

    input_path = Path(input_path)

    print(f"[INPUT PATH] {input_path}")
    print(f"[ABSOLUTE PATH] {input_path.resolve()}")

    if not input_path.exists():

        raise FileNotFoundError(
            f"Input file does not exist:\n{input_path}"
        )

    print(f"[INPUT SIZE] {input_path.stat().st_size / 1024:.2f} KB")

    output_path = temp_file(".webp")

    # Important:
    # [0] means take only first frame if input is animated.
    # This prevents tray icon from becoming animated / too large.
    input_first_frame = f"{input_path}[0]"

    cmd = [
        "magick",
        input_first_frame,

        "-resize", "96x96",

        "-background", "none",
        "-gravity", "center",
        "-extent", "96x96",

        "-strip",

        "-quality", "40",

        str(output_path)
    ]

    run_command(cmd)

    if not output_path.exists():

        raise RuntimeError(
            f"Tray icon output was not created:\n{output_path}"
        )

    size_kb = output_path.stat().st_size / 1024

    print(f"[TRAY ICON CREATED] {output_path}")
    print(f"[TRAY ICON SIZE] {size_kb:.2f} KB")

    if size_kb > 50:

        print("[TRAY ICON TOO LARGE] Retrying with lower quality...")

        retry_path = temp_file(".webp")

        retry_cmd = [
            "magick",
            input_first_frame,

            "-resize", "96x96",

            "-background", "none",
            "-gravity", "center",
            "-extent", "96x96",

            "-strip",

            "-quality", "25",

            str(retry_path)
        ]

        run_command(retry_cmd)

        retry_size_kb = retry_path.stat().st_size / 1024

        print(f"[RETRY TRAY ICON CREATED] {retry_path}")
        print(f"[RETRY TRAY ICON SIZE] {retry_size_kb:.2f} KB")

        if retry_size_kb > 50:

            raise RuntimeError(
                f"Tray icon still too large after retry: {retry_size_kb:.2f}KB"
            )

        output_path = retry_path

    print(f"[TRAY ICON SUCCESS] {output_path}")

    return output_path