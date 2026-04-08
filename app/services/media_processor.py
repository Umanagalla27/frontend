import os
import base64
import cv2
from PIL import Image
from io import BytesIO
from typing import List, Optional

class MediaProcessor:
    @staticmethod
    def encode_image(file_path: str) -> str:
        with open(file_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')

    @staticmethod
    def preprocess_image(file_path: str, max_size: tuple = (1024, 1024)) -> str:
        with Image.open(file_path) as img:
            # Resize while maintaining aspect ratio
            img.thumbnail(max_size)
            # Convert to RGB if necessary (e.g., for PNG with transparency)
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            buffered = BytesIO()
            img.save(buffered, format="JPEG")
            return base64.b64encode(buffered.getvalue()).decode('utf-8')

    @staticmethod
    def extract_video_frames(file_path: str, max_frames: int = 5) -> List[str]:
        frames = []
        cap = cv2.VideoCapture(file_path)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        if total_frames <= 0:
            return frames
            
        # Extract frames at equal intervals
        interval = max(1, total_frames // max_frames)
        
        for i in range(0, total_frames, interval):
            if len(frames) >= max_frames:
                break
                
            cap.set(cv2.CAP_PROP_POS_FRAMES, i)
            ret, frame = cap.read()
            if not ret:
                break
                
            # Convert frame to JPEG and then base64
            _, buffer = cv2.imencode('.jpg', frame)
            frame_base64 = base64.b64encode(buffer).decode('utf-8')
            frames.append(frame_base64)
            
        cap.release()
        return frames

    @staticmethod
    def get_media_type(file_path: str) -> str:
        ext = file_path.split('.')[-1].lower()
        if ext in ['jpg', 'jpeg', 'png']:
            return 'image'
        elif ext in ['mp4', 'mov']:
            return 'video'
        else:
            return 'unknown'

media_processor = MediaProcessor()
