

import cv2
import os

# Video path
video_path = "videos/test.mp4.mp4"

# Print path information
print("Video Path:", os.path.abspath(video_path))
print("File Exists:", os.path.exists(video_path))

# Open video
cap = cv2.VideoCapture(video_path)

print("Opened:", cap.isOpened())

if cap.isOpened():
    ret, frame = cap.read()
    print("First Frame Read:", ret)

cap.release()