import cv2
import mediapipe as mp
import numpy as np
import base64
import io

mp_pose = mp.solutions.pose

def calculate_angle(a, b, c):
    """Calculate angle between three points"""
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)

    radians = np.arctan2(c[1]-b[1], c[0]-b[0]) - np.arctan2(a[1]-b[1], a[0]-b[0])
    angle = np.abs(radians*180.0/np.pi)

    if angle > 180.0:
        angle = 360 - angle
    return angle

def get_posture_score(image_bytes):
    # Decode image from bytes
    nparr = np.frombuffer(image_bytes, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    # Get image dimensions
    h, w, _ = image.shape

    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    with mp_pose.Pose(static_image_mode=True) as pose:
        results = pose.process(image_rgb)
        if not results.pose_landmarks:
            return {"error": "No person detected in the image. Please ensure you are fully visible."}

        def encode_image(img):
            """Encodes an OpenCV image to a Base64 string."""
            _, buffer = cv2.imencode('.jpg', img)
            # Use io.BytesIO to handle the buffer in memory
            jpg_as_text = base64.b64encode(buffer).decode('utf-8')
            return f"data:image/jpeg;base64,{jpg_as_text}"

        landmarks = results.pose_landmarks.landmark

        # Get landmarks for both sides
        left_ear = landmarks[mp_pose.PoseLandmark.LEFT_EAR.value]
        left_shoulder = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value]
        left_hip = landmarks[mp_pose.PoseLandmark.LEFT_HIP.value]
        right_ear = landmarks[mp_pose.PoseLandmark.RIGHT_EAR.value]
        right_shoulder = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value]
        right_hip = landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value]
        right_knee = landmarks[mp_pose.PoseLandmark.RIGHT_KNEE.value]

        # --- Robust Side Detection ---
        # The shoulder is the most reliable landmark for determining a profile view.
        # If the left shoulder is significantly more visible than the right, it's a left view.
        # We add a small tolerance (0.1) to avoid issues with noisy data.
        left_shoulder_visibility = left_shoulder.visibility
        right_shoulder_visibility = right_shoulder.visibility
        
        if left_shoulder_visibility > right_shoulder_visibility + 0.1:
            return {"error": "Left view of person detected, can't proceed further. Please provide a right-side view."}

        threshold = 0.3
        # Check if right side landmarks are visible
        if (right_ear.visibility < threshold or
            right_shoulder.visibility < threshold or # Ear is needed for secondary check
            right_hip.visibility < threshold or
            right_knee.visibility < threshold):
            return {"error": "Right side body landmarks are not clearly visible. Cannot calculate posture score."}
        
        # --- Draw Landmarks on Image ---
        # Convert landmark coordinates to image pixels
        ear_px = (int(right_ear.x * w), int(right_ear.y * h))
        shoulder_px = (int(right_shoulder.x * w), int(right_shoulder.y * h))
        hip_px = (int(right_hip.x * w), int(right_hip.y * h))
        knee_px = (int(right_knee.x * w), int(right_knee.y * h))

        # --- Primary Angle Calculation (Knee, Hip, Shoulder) ---
        knee = [right_knee.x, right_knee.y]
        hip = [right_hip.x, right_hip.y]
        shoulder = [right_shoulder.x, right_shoulder.y]

        # Initial angle calculation
        body_angle = calculate_angle(shoulder, hip, knee)

        # --- Determine Score and Status ---
        head_angle = None # Initialize head_angle
        if body_angle > 120:
            score = -50
            status = "Too much relaxed"
        elif 95 <= body_angle < 120:
            score = 100
            status = "Perfect Posture"
        elif 80 <= body_angle < 95:
            score = 50
            status = "Moderate Slouch"
        else: # Severe Slouch
            ear = [right_ear.x, right_ear.y]
            head_angle = calculate_angle(ear, shoulder, hip)
            if head_angle > 170:
                status = "Severe Slouch but good head alignment"
                score = 40
            elif 140 <= head_angle < 150:
                status = "Severe Slouch with potential for headaches"
                score = 20
            else:
                status = "Severe Slouch, high chance of neck pain and eye strain"
                score = 10

        # --- Image drawing logic is now removed to keep the original image clean ---
        # cv2.line(image, shoulder_px, hip_px, (255, 255, 0), 3)
        # cv2.line(image, hip_px, knee_px, (255, 255, 0), 3)
        # cv2.putText(image, f"{body_angle:.1f}", hip_px, cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 5, cv2.LINE_AA)
        # cv2.putText(image, f"{body_angle:.1f}", hip_px, cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2, cv2.LINE_AA)
        # if head_angle: # Only draw head line if it was calculated
        #     cv2.line(image, ear_px, shoulder_px, (0, 255, 255), 3)
        # for lm_px in [ear_px, shoulder_px, hip_px, knee_px]:
        #     cv2.circle(image, lm_px, 8, (0, 0, 255), -1)

        # --- Prepare and return the final result ---
        # The processed_image is no longer encoded and sent back.
        # processed_image_b64 = encode_image(image)
        # result = {"posture_score": score, "status": status, "processed_image": processed_image_b64}
        result = {"posture_score": score, "status": status}
        result["angle" if not head_angle else "primary_angle"] = body_angle
        if head_angle:
            result["head_angle"] = head_angle
        return result
