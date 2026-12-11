"""Prepare a small clearly labelled real-person pipeline fixture, not a live mocap benchmark."""
import math
from pathlib import Path
import urllib.request
import cv2

ROOT=Path(__file__).resolve().parents[2]
folder=ROOT/'data/tests/fixtures';folder.mkdir(parents=True,exist_ok=True)
source=folder/'pose.jpg'
source.write_bytes(urllib.request.urlopen('https://storage.googleapis.com/mediapipe-assets/pose.jpg',timeout=30).read())
image=cv2.imread(str(source));h,w=image.shape[:2]
video=cv2.VideoWriter(str(folder/'pose-motion.avi'),cv2.VideoWriter_fourcc(*'MJPG'),15,(w,h))
for i in range(30):
    matrix=cv2.getRotationMatrix2D((w/2,h/2),3*math.sin(i/10),1)
    video.write(cv2.warpAffine(image,matrix,(w,h)))
video.release()
print('30 transformed frames of the official MediaPipe person image; not live-performance validation.')
