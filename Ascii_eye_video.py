from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


# ============================================================
# CONFIGURATION
# ============================================================

INPUT_FILENAME = "Your Video File Name"
OUTPUT_FILENAME = "ascii_eyes_color.mp4"

ASCII_WIDTH = 150
FONT_SIZE = 12

COLOR_BOOST = 1.25
BRIGHTNESS_BOOST = 1.15
BRIGHTNESS_OFFSET = 15

OUTPUT_FPS = None  # None = preserve original FPS

ASCII_CHARS = list("   ..,:;-=+*#%@")

# Resolve paths relative to this script
BASE_DIR = Path(__file__).resolve().parent

INPUT_VIDEO = BASE_DIR / INPUT_FILENAME
OUTPUT_VIDEO = BASE_DIR / OUTPUT_FILENAME


# ============================================================
# FONT DETECTION
# ============================================================

def get_monospace_font(size):

    font_candidates = [
        # macOS
        "/System/Library/Fonts/Menlo.ttc",
        "/System/Library/Fonts/Supplemental/Courier New.ttf",

        # Windows
        "C:/Windows/Fonts/consola.ttf",
        "C:/Windows/Fonts/cour.ttf",

        # Linux
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    ]

    for font_path in font_candidates:

        if Path(font_path).exists():

            try:
                font = ImageFont.truetype(font_path, size)
                print(f"Using font: {font_path}")
                return font

            except Exception:
                continue

    print("Warning: No system monospace font found.")
    print("Using Pillow default font.")

    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


# ============================================================
# BUILD ASCII CHARACTER ATLAS
# ============================================================

def build_char_atlas(font):

    bbox = font.getbbox("A")

    char_w = bbox[2] - bbox[0]
    char_h = (bbox[3] - bbox[1]) + 2

    atlas = np.zeros(
        (len(ASCII_CHARS), char_h, char_w, 1),
        dtype=np.float32
    )

    for i, ch in enumerate(ASCII_CHARS):

        if ch != " ":

            tile = Image.new(
                "L",
                (char_w, char_h),
                color=0
            )

            draw = ImageDraw.Draw(tile)

            draw.text(
                (0, 0),
                ch,
                fill=255,
                font=font
            )

            atlas[i, :, :, 0] = (
                np.array(tile, dtype=np.float32) / 255.0
            )

    return atlas


# ============================================================
# FRAME PROCESSING
# ============================================================

def frame_to_color_ascii_fast(frame, atlas):

    gray = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2GRAY
    )

    # Handle nearly black frames
    if np.mean(gray) < 8:

        processed = np.zeros_like(gray)
        color_bgr = np.zeros_like(frame)

    else:

        # Local contrast enhancement
        clahe = cv2.createCLAHE(
            clipLimit=3.5,
            tileGridSize=(8, 8)
        )

        enhanced = clahe.apply(gray)

        # Sharpening
        blur = cv2.GaussianBlur(
            enhanced,
            (0, 0),
            3.0
        )

        sharpened = cv2.addWeighted(
            enhanced,
            1.8,
            blur,
            -0.8,
            0
        )

        # Dynamic contrast stretching
        p2, p98 = np.percentile(
            sharpened,
            (5, 96)
        )

        if p98 > p2:

            stretched = np.clip(
                (sharpened - p2) *
                (255.0 / (p98 - p2)),
                0,
                255
            ).astype(np.uint8)

        else:

            stretched = sharpened

        # Edge enhancement
        edges = cv2.Canny(
            cv2.GaussianBlur(
                enhanced,
                (5, 5),
                0
            ),
            30,
            90
        )

        edges_thick = cv2.dilate(
            edges,
            np.ones((2, 2), np.uint8),
            iterations=1
        )

        processed = np.where(
            edges_thick > 0,
            (stretched * 0.25).astype(np.uint8),
            stretched
        )

        # Enhance original colors
        hsv = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2HSV
        ).astype(np.float32)

        hsv[:, :, 1] = np.clip(
            hsv[:, :, 1] * COLOR_BOOST,
            0,
            255
        )

        hsv[:, :, 2] = np.clip(
            hsv[:, :, 2] * BRIGHTNESS_BOOST
            + BRIGHTNESS_OFFSET,
            0,
            255
        )

        color_bgr = cv2.cvtColor(
            hsv.astype(np.uint8),
            cv2.COLOR_HSV2BGR
        )

    # Resize frame to ASCII grid
    height, width = processed.shape

    new_height = max(
        1,
        int(
            ASCII_WIDTH *
            (height / width) *
            0.52
        )
    )

    resized_gray = cv2.resize(
        processed,
        (ASCII_WIDTH, new_height),
        interpolation=cv2.INTER_AREA
    )

    resized_color = cv2.resize(
        color_bgr,
        (ASCII_WIDTH, new_height),
        interpolation=cv2.INTER_AREA
    )

    # Map brightness to ASCII characters
    indices = np.clip(
        (
            resized_gray.astype(np.float32)
            / 256.0
            * len(ASCII_CHARS)
        ).astype(int),
        0,
        len(ASCII_CHARS) - 1
    )

    # Generate character grid
    glyph_grid = atlas[indices]

    # Apply original frame colors
    colored_grid = (
        glyph_grid
        * resized_color[:, :, None, None, :].astype(np.float32)
    )

    # Assemble final image
    out_img = colored_grid.transpose(
        0, 2, 1, 3, 4
    ).reshape(
        new_height * atlas.shape[1],
        ASCII_WIDTH * atlas.shape[2],
        3
    )

    return np.clip(
        out_img,
        0,
        255
    ).astype(np.uint8)


# ============================================================
# MAIN VIDEO PROCESSING
# ============================================================

def main():

    print("\n======================================")
    print("       COLOR ASCII VIDEO RENDERER")
    print("======================================\n")

    # Check input video
    if not INPUT_VIDEO.exists():

        print("ERROR: Input video not found!")
        print(f"Expected location: {INPUT_VIDEO}")
        print("\nPlace your video in the same folder as this script.")
        sys.exit(1)

    # Open video
    cap = cv2.VideoCapture(str(INPUT_VIDEO))

    if not cap.isOpened():

        print("ERROR: Could not open input video.")
        sys.exit(1)

    # Read video properties
    original_fps = cap.get(cv2.CAP_PROP_FPS)

    if not np.isfinite(original_fps) or original_fps <= 0:
        original_fps = 30.0

    fps = OUTPUT_FPS or original_fps

    total_frames = int(
        cap.get(cv2.CAP_PROP_FRAME_COUNT)
    )

    print(f"Input:  {INPUT_FILENAME}")
    print(f"FPS:    {fps:.2f}")
    print(f"Frames: {total_frames}")
    print(f"Output: {OUTPUT_FILENAME}\n")

    # Build font atlas
    font = get_monospace_font(FONT_SIZE)
    atlas = build_char_atlas(font)

    video_writer = None
    frame_count = 0

    try:

        while True:

            ret, frame = cap.read()

            if not ret:
                break

            ascii_frame = frame_to_color_ascii_fast(
                frame,
                atlas
            )

            # Initialize writer using first frame dimensions
            if video_writer is None:

                h, w, _ = ascii_frame.shape

                fourcc = cv2.VideoWriter_fourcc(
                    *"mp4v"
                )

                video_writer = cv2.VideoWriter(
                    str(OUTPUT_VIDEO),
                    fourcc,
                    fps,
                    (w, h)
                )

                if not video_writer.isOpened():

                    raise RuntimeError(
                        "Could not initialize MP4 video writer. "
                        "Check your OpenCV codec support."
                    )

            video_writer.write(ascii_frame)

            frame_count += 1

            # Progress indicator
            if frame_count % 30 == 0:

                if total_frames > 0:

                    progress = (
                        frame_count / total_frames
                    ) * 100

                    print(
                        f"\rRendering: {progress:.1f}% "
                        f"({frame_count}/{total_frames})",
                        end="",
                        flush=True
                    )

                else:

                    print(
                        f"\rRendered frames: {frame_count}",
                        end="",
                        flush=True
                    )

    finally:

        cap.release()

        if video_writer is not None:
            video_writer.release()

    print("\n")

    if frame_count == 0:

        print("ERROR: No frames were processed.")
        sys.exit(1)

    if video_writer is None:

        print("ERROR: Video output was not created.")
        sys.exit(1)

    print("======================================")
    print("          RENDER COMPLETE")
    print("======================================")
    print(f"\nProcessed frames: {frame_count}")
    print(f"Saved to: {OUTPUT_VIDEO}\n")


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    try:
        main()

    except KeyboardInterrupt:

        print("\nRendering interrupted by user.")
        sys.exit(1)

    except Exception as error:

        print(f"\nERROR: {error}")
        sys.exit(1)
