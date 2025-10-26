# Car Parking Detection (Tkinter GUI)

This is a small Python project that provides a Tkinter GUI for uploading an image or a video, previewing it, and running a simple parking-space detection algorithm (OpenCV-based). It uses a pickled `CarParkPos` file (if present) to locate parking slots.

## What this does
- Upload an image or a video file from disk.
- Immediately shows a preview inside the GUI.
- Clicking `Start` stops the preview and performs the detection pipeline:
  - Grayscale → Gaussian blur → adaptive threshold → median blur → dilation
  - Counts non-zero pixels in each parking slot area and draws rectangles
  - Displays free/occupied counts on the image/video

## Files of interest
- `main.py` - The GUI application.
- `CarParkPos` - (optional) pickled Python list of parking slot top-left coordinates ([(x1,y1),(x2,y2),...]). If missing, the app still runs but no parking slots are annotated.
- `carPark.mp4`, `carParkImg.png` - example media files (if you have them in the repo).
- `requirements.txt` - dependencies to install.

## Requirements
- Python 3.8+ (tested on 3.11+)
- Packages: listed in `requirements.txt` (opencv-python, numpy, Pillow, cvzone). cvzone is optional: the application uses plain OpenCV for text if cvzone isn't available.

## Recommended setup (Windows PowerShell)
1. Create a virtual environment and activate it:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```
2. Upgrade pip and install dependencies:
```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Running the app
From the project root in PowerShell:
```powershell
# activate venv if not already active
.\.venv\Scripts\Activate.ps1
python main.py
```

Usage notes
- Use `Upload File` to select an image or video. The preview appears immediately.
- Click `Start` to begin detection (the preview will be stopped first and the annotated output shown).
- For videos you can `Pause`/`Resume` while the processing thread runs.

CarParkPos format
- The app expects `CarParkPos` to be a Python-pickled list of (x,y) top-left coordinates of parking slots. Example:
```py
[(10, 20), (130, 22), (250, 25)]
```
- If you want an interactive tool to pick/save slots, tell me and I can add a `ParkingSpacePicker.py` GUI.

Troubleshooting
- If the GUI doesn't open, make sure your virtual environment is active and dependencies are installed.
- If you see codec/ffmpeg errors when processing videos, make sure only one process/capture is reading a video file at a time. The app stops the preview before processing to avoid this.
- If you want better-looking text boxes around counts, install `cvzone` (already listed). The app falls back to `cv2.putText` if `cvzone` is unavailable.

License / Attribution
- No license is included. Add one if you plan to share.
# Car Parking Space Detection Project

This project demonstrates a simple car parking space detection system using OpenCV and cvzone. It allows you to mark parking spaces on a static image, and then it detects the occupancy of these spaces in a video feed. The project was inspired by [Murtaza's Computer Vision Zone](https://www.computervision.zone/) course.

## Table of Contents
- [Overview](#overview)
- [Installation](#installation)
- [Usage](#usage)
- [Files and Folders](#files-and-folders)
- [Contributing](#contributing)
- [License](#license)
- [Credits](#credits)

## Overview

The main goal of this project is to detect and monitor car parking spaces. It consists of two main parts:

1. **parkingspacepicker.py**: This Python script allows you to manually select parking space coordinates on a static image (`carParkImg.png`). You can left-click to mark parking spaces and right-click to remove them. The coordinates are saved in a file named `CarParkPos` using pickle.

2. **main.py**: This Python script reads the saved parking space coordinates and processes a video feed (`carPark.mp4`) to detect the occupancy of parking spaces. It displays the video with marked parking spaces and updates the count of free spaces in real-time.

## Installation

1. Clone this repository to your local machine:

   ```bash
   git clone https://github.com/harshbafnaa/car-parking-detection.git
   ```

2. Install the required dependencies, including OpenCV and cvzone:

   ```bash
   pip install opencv-python-headless
   pip install numpy
   pip install cvzone
   ```

3. Ensure you have the following files in your project folder:

   - `carPark.mp4` (video file)
   - `carParkImg.png` (static image of the parking lot)
   - `parkingspacepicker.py`
   - `main.py`

## Usage

1. Run `parkingspacepicker.py` to mark the parking spaces on the static image. Left-click to add parking spaces and right-click to remove them. The coordinates will be saved in `CarParkPos`.

2. Run `main.py` to start processing the video feed and detecting parking space occupancy. The video will display with marked parking spaces and a count of free spaces.

## Files and Folders

- `carPark.mp4`: Input video file containing the parking lot footage.
- `carParkImg.png`: Static image of the parking lot for marking parking spaces.
- `parkingspacepicker.py`: Script to select and save parking space coordinates.
- `main.py`: Script for processing the video and detecting parking space occupancy.
- `CarParkPos`: Binary file containing saved parking space coordinates (created by `parkingspacepicker.py`).

## Contributing

Contributions to this project are welcome! If you have any ideas, improvements, or bug fixes, please create a pull request. Feel free to open issues for discussions or feature requests.

## License

This project is licensed under the MIT License.

## Credits

- Original inspiration and educational content provided by [Murtaza's Computer Vision Zone](https://www.computervision.zone/).
- Course link: [Computer Vision Zone YouTube Course](https://www.youtube.com/watch?v=caKnQlCMIYI).
- This project was created by [Harsha Bfna](https://github.com/harshbafnaa)