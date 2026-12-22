# Her_eyes


# Color ASCII Video Renderer

A Python-based video processing tool that transforms ordinary
video footage into colorful ASCII art video.

Works on:
- macOS
- Windows
- Linux

## Features

- Converts video frames into ASCII characters.
- Preserves original frame colors.
- Enhances contrast and brightness.
- Adds edge enhancement for better details.
- Automatically detects available system fonts.
- Automatically resolves file paths.
- Exports the result as MP4.

## Project Structure

ASCII_Video/

│

├── Ascii_eye_video.py

├── README.md

└── my_video.mp4

## IMPORTANT: Set Your Original Video Filename

**Before running the script, you MUST enter the name of your original video file on line 13 of `ascii_video.py`.**

Find this line:

```python
INPUT_FILENAME = "1101.mov"
```

Replace `1101.mov` with the exact filename of your original video.

For example, if your original video is called `my_video.mp4`, change it to:

```python
INPUT_FILENAME = "my_video.mp4"
```

Make sure:
- The video is in the same folder as `ascii_video.py`.
- You include the correct file extension (`.mov`, `.mp4`, etc.).
- The filename matches exactly, including spaces and capital letters.

You do not need to change anything else.

## Requirements

Python 3.9 or newer is recommended.

Required libraries:
- OpenCV
- NumPy
- Pillow

## Installation

### 1. Install Python

Download Python:

https://www.python.org/downloads/

### 2. Install dependencies

Open Terminal (macOS/Linux) or Command Prompt (Windows).

Run:

```bash
python -m pip install opencv-python numpy pillow
```

On macOS, you can also use:

```bash
python3 -m pip install opencv-python numpy pillow
```

## How to Run

### 1. Add your original video

Place your original video in the same folder as `ascii_video.py`.

### 2. Set the filename

Follow the instructions in the IMPORTANT section above.

### 3. Run the script

macOS:

```bash
python3 ascii_video.py
```

Windows:

```bash
python ascii_video.py
```

### 4. Wait for rendering

The script will process your video frame by frame.

### 5. Find your output

The finished video will automatically be saved as:

`ascii_eyes_color.mp4`

in the same folder as the Python script.

## Customization

You can customize these settings at the beginning of `ascii_video.py`:

| Setting | Description |
|---|---|
| INPUT_FILENAME | Original video filename |
| OUTPUT_FILENAME | Generated video filename |
| ASCII_WIDTH | Horizontal ASCII character count |
| FONT_SIZE | ASCII character size |
| COLOR_BOOST | Color saturation multiplier |
| OUTPUT_FPS | Output FPS; None preserves original |

## Troubleshooting

### Video cannot be opened

Check that:
- The filename on line 14 is correct.
- The video is in the same folder as the Python script.
- The video format is supported by your OpenCV installation.

### Font not found

The program automatically searches for common system monospace fonts and uses a fallback if necessary.

### MP4 output does not play

Try opening the output using VLC Media Player.

## Notes

- Rendering speed depends on video resolution, duration, and computer performance.
- The original video is not modified.
- The output is saved as an MP4 file.
- Compatible with macOS, Windows, and Linux.

Free to use and modify for personal projects.
