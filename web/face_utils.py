"""
Face recognition utility functions
"""
import cv2
import face_recognition
import pickle
import numpy as np
import base64
from config import Config


def decode_image_from_base64(image_data):
    """
    Decode base64 image data to OpenCV image
    
    Args:
        image_data (str): Base64 encoded image string
        
    Returns:
        numpy.ndarray: OpenCV image or None if failed
    """
    try:
        image_bytes = base64.b64decode(image_data.split(',')[1])
        nparr = np.frombuffer(image_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        return frame
    except Exception:
        return None


def detect_and_encode_face(frame):
    """
    Detect face in frame and generate encoding
    
    Args:
        frame (numpy.ndarray): OpenCV image
        
    Returns:
        tuple: (success, encoding or error_message)
    """
    face_locations = face_recognition.face_locations(frame)
    
    if not face_locations:
        return False, "No face detected. Please try again with a clear view."
    
    if len(face_locations) > 1:
        return False, "Multiple faces detected. Please ensure only one person is in frame."
    
    encoding = face_recognition.face_encodings(frame, face_locations)[0]
    return True, encoding


def pickle_encoding(encoding):
    """
    Serialize face encoding
    
    Args:
        encoding (numpy.ndarray): Face encoding
        
    Returns:
        bytes: Pickled encoding
    """
    return pickle.dumps(encoding)


def unpickle_encoding(data):
    """
    Deserialize face encoding
    
    Args:
        data (bytes): Pickled encoding
        
    Returns:
        numpy.ndarray: Face encoding
    """
    return pickle.loads(data)


def recognize_faces(frame, known_encodings, known_names, known_rolls):
    """
    Recognize faces in a frame
    
    Args:
        frame (numpy.ndarray): OpenCV image
        known_encodings (list): List of known face encodings
        known_names (list): List of corresponding names
        known_rolls (list): List of corresponding roll numbers
        
    Returns:
        tuple: (processed_frame, recognized_persons)
            recognized_persons is a list of dicts with name, roll, match_percent
    """
    # Downscale for speed
    small_frame = cv2.resize(frame, (0, 0), fx=Config.FRAME_SCALE, fy=Config.FRAME_SCALE)
    rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
    
    # Detect faces
    face_locations = face_recognition.face_locations(rgb_small)
    encodings = face_recognition.face_encodings(rgb_small, face_locations)
    
    recognized_persons = []
    
    for encoding, loc in zip(encodings, face_locations):
        distances = face_recognition.face_distance(known_encodings, encoding)
        name, roll, match_percent = "Unknown", None, 0
        
        if len(distances) > 0:
            best_idx = np.argmin(distances)
            distance = distances[best_idx]
            match_percent = max(0, 100 * (1 - distance))
            
            if distance < Config.FACE_RECOGNITION_THRESHOLD:
                name = known_names[best_idx]
                roll = known_rolls[best_idx]
                recognized_persons.append({
                    'name': name,
                    'roll': roll,
                    'match_percent': int(match_percent)
                })
        
        # Scale back up and draw
        scale_factor = int(1 / Config.FRAME_SCALE)
        top, right, bottom, left = [v * scale_factor for v in loc]
        color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
        
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
        cv2.putText(frame, f"{name} ({int(match_percent)}%)",
                   (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.75, color, 2)
    
    return frame, recognized_persons


def add_text_to_frame(frame, text, position=(10, 30), color=(0, 0, 255)):
    """
    Add text overlay to frame
    
    Args:
        frame (numpy.ndarray): OpenCV image
        text (str): Text to display
        position (tuple): (x, y) coordinates
        color (tuple): BGR color tuple
        
    Returns:
        numpy.ndarray: Frame with text
    """
    cv2.putText(frame, text, position, cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
    return frame
