from services.s3_service import upload_file

url = upload_file(
    "/Users/cheongray/tiktok_debug/animated/arms_flailing.webp",
    "packs/test_pack/arms_flailing.webp"
)

print(url)