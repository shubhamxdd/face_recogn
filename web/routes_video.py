"""
Flask routes for video streaming
"""
from flask import Blueprint, Response, jsonify
from camera import generate_frames, stop_camera

video = Blueprint('video', __name__, url_prefix='/api')


@video.route('/video/feed')
def video_feed():
    """Video streaming endpoint for face recognition"""
    return Response(
        generate_frames(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )


@video.route('/camera/stop', methods=['POST'])
def stop_camera_endpoint():
    """Stop the camera and release resources"""
    success, message = stop_camera()
    
    if success:
        return jsonify({'success': True, 'message': message})
    else:
        return jsonify({'success': False, 'message': message}), 500
