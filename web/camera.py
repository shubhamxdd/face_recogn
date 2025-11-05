"""
Camera management and video streaming utilities
"""
import cv2
import sys
import os
from config import Config

# Add parent directory to import mark_attendance
sys.path.append(Config.BASE_DIR)
from mark_attendance import mark_attendance

from database import get_all_students_with_embeddings
from face_utils import recognize_faces, unpickle_encoding, add_text_to_frame


class CameraManager:
    """Manages camera resources"""
    
    def __init__(self):
        self.camera = None
        self.is_active = False
    
    def start(self):
        """Start camera capture"""
        if self.camera is None:
            self.camera = cv2.VideoCapture(0)
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, Config.CAMERA_WIDTH)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, Config.CAMERA_HEIGHT)
            self.is_active = True
        return self.camera
    
    def stop(self):
        """Stop and release camera"""
        if self.camera is not None:
            self.camera.release()
            self.camera = None
            self.is_active = False
    
    def read_frame(self):
        """Read a frame from camera"""
        if self.camera is not None:
            return self.camera.read()
        return False, None


# Global camera instance
camera_manager = CameraManager()


def generate_frames():
    """
    Generator function for video streaming with face recognition
    
    Yields:
        bytes: JPEG frame data for MJPEG streaming
    """
    try:
        # Load known faces from database
        rows = get_all_students_with_embeddings()
        
        # Start camera
        camera_manager.start()
        
        if not rows:
            # No registered students - show message
            while True:
                success, frame = camera_manager.read_frame()
                if not success:
                    break
                
                frame = add_text_to_frame(frame, "No registered students")
                
                ret, buffer = cv2.imencode('.jpg', frame)
                frame_bytes = buffer.tobytes()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        else:
            # Prepare known faces
            known_encodings = [unpickle_encoding(emb) for _, _, emb in rows]
            known_names = [name for name, _, _ in rows]
            known_rolls = [roll for _, roll, _ in rows]
            
            # Main recognition loop
            while True:
                success, frame = camera_manager.read_frame()
                if not success:
                    break
                
                # Recognize faces and draw boxes
                frame, recognized_persons = recognize_faces(
                    frame, known_encodings, known_names, known_rolls
                )
                
                # Mark attendance for recognized persons
                for person in recognized_persons:
                    mark_attendance(person['name'], person['roll'])
                
                # Encode and yield frame
                ret, buffer = cv2.imencode('.jpg', frame)
                frame_bytes = buffer.tobytes()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
    
    finally:
        # Always cleanup camera
        camera_manager.stop()


def stop_camera():
    """
    Stop the camera and release resources
    
    Returns:
        tuple: (success, message)
    """
    try:
        camera_manager.stop()
        return True, "Camera stopped successfully"
    except Exception as e:
        return False, str(e)
