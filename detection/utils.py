import cv2
import numpy as np
import os

class VideoProcessor:
    """Process videos and extract frames for detection"""
    
    @staticmethod
    def extract_frames(video_path, num_frames=20):
        """Extract frames from video"""
        frames = []
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            print(f"ERROR: Cannot open video: {video_path}")
            return frames
        
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        
        print(f"Video Info - Total Frames: {total_frames}, FPS: {fps}")
        
        if total_frames == 0:
            print("ERROR: Video has 0 frames")
            cap.release()
            return frames
        
        # Sample frames evenly
        step = max(1, total_frames // num_frames)
        frame_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            if frame_count % step == 0:
                frames.append(frame)
                if len(frames) >= num_frames:
                    break
            
            frame_count += 1
        
        cap.release()
        print(f"Extracted {len(frames)} frames")
        return frames


class SimpleMotionDetector:
    """
    Simple but effective motion detector
    Based on frame-to-frame differences
    """
    
    @staticmethod
    def calculate_motion(frame1, frame2):
        """Calculate motion between two frames"""
        try:
            # Convert to grayscale
            gray1 = cv2.cvtColor(frame1, cv2.COLOR_BGR2GRAY)
            gray2 = cv2.cvtColor(frame2, cv2.COLOR_BGR2GRAY)
            
            # Apply GaussianBlur to reduce noise
            gray1 = cv2.GaussianBlur(gray1, (21, 21), 0)
            gray2 = cv2.GaussianBlur(gray2, (21, 21), 0)
            
            # Calculate difference
            diff = cv2.absdiff(gray1, gray2)
            
            # Threshold
            _, thresh = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)
            
            # Find contours
            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Sum areas of all contours
            total_area = sum([cv2.contourArea(c) for c in contours])
            
            # Calculate motion percentage
            frame_area = gray1.shape[0] * gray1.shape[1]
            motion_percentage = (total_area / frame_area) * 100
            
            return motion_percentage
        
        except Exception as e:
            print(f"Error calculating motion: {e}")
            return 0.0
    
    @staticmethod
    def detect(video_path):
        """
        Detect suspicious activity in video
        Returns: (is_suspicious, confidence_score)
        """
        print(f"\n=== Starting Motion Detection ===")
        
        try:
            # Extract frames
            frames = VideoProcessor.extract_frames(video_path, num_frames=20)
            
            if len(frames) < 2:
                print("ERROR: Not enough frames to analyze")
                return False, 0.0
            
            print(f"Analyzing {len(frames)} frames for motion...")
            
            # Calculate motion between consecutive frames
            motion_values = []
            
            for i in range(len(frames) - 1):
                motion = SimpleMotionDetector.calculate_motion(frames[i], frames[i + 1])
                motion_values.append(motion)
                print(f"Frame {i} -> {i+1}: {motion:.2f}% motion")
            
            # Calculate statistics
            avg_motion = np.mean(motion_values)
            max_motion = np.max(motion_values)
            motion_above_threshold = sum([1 for m in motion_values if m > 5.0])
            
            print(f"\n--- Motion Statistics ---")
            print(f"Average Motion: {avg_motion:.2f}%")
            print(f"Max Motion: {max_motion:.2f}%")
            print(f"Frames with >5% motion: {motion_above_threshold}/{len(motion_values)}")
            
            # Decision logic
            # Suspicious if:
            # - Average motion > 8% OR
            # - More than 50% of frames have >5% motion OR
            # - Max motion > 15%
            
            is_suspicious = (
                avg_motion > 8.0 or 
                (motion_above_threshold / len(motion_values)) > 0.5 or
                max_motion > 15.0
            )
            
            # Confidence = average motion capped at 100
            confidence = min(avg_motion * 10, 100.0)
            
            print(f"\nSuspicious: {is_suspicious}")
            print(f"Confidence: {confidence:.2f}%")
            print("=== Detection Complete ===\n")
            
            return is_suspicious, confidence
        
        except Exception as e:
            print(f"FATAL ERROR: {str(e)}")
            import traceback
            traceback.print_exc()
            return False, 0.0