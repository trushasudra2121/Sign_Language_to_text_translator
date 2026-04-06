"""
Camera diagnostic tool - helps identify why collect_data.py shows black screen
Run: python diagnose_camera.py
"""

import cv2
import numpy as np
import time

def diagnose():
    print("=== Camera Diagnostic Tool ===\n")
    
    # Test different backends
    backends = [
        ('Default', None),
        ('DSHOW', cv2.CAP_DSHOW if hasattr(cv2, 'CAP_DSHOW') else None),
        ('MSMF', cv2.CAP_MSMF if hasattr(cv2, 'CAP_MSMF') else None),
    ]
    
    for camera_idx in range(3):
        print(f"\n{'='*60}")
        print(f"Testing Camera Index: {camera_idx}")
        print('='*60)
        
        for backend_name, backend in backends:
            if backend is None and backend_name != 'Default':
                continue
                
            try:
                print(f"\n  Backend: {backend_name}...", end=" ", flush=True)
                cap = cv2.VideoCapture(camera_idx) if backend is None else cv2.VideoCapture(camera_idx, backend)
                
                if not cap or not cap.isOpened():
                    print("❌ Cannot open")
                    if cap:
                        cap.release()
                    continue
                
                # Configure
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                
                print("✓ Opened", end="")
                
                # Test frames
                black_count = 0
                valid_count = 0
                
                print("\n    Reading frames: ", end="", flush=True)
                for i in range(30):
                    ret, frame = cap.read()
                    if ret and frame is not None and frame.size > 0:
                        brightness = np.mean(frame)
                        if brightness < 15:
                            black_count += 1
                            print(".", end="", flush=True)
                        else:
                            valid_count += 1
                            print("✓", end="", flush=True)
                    else:
                        print("✗", end="", flush=True)
                    time.sleep(0.1)
                
                print()
                print(f"    Valid frames: {valid_count}/30")
                print(f"    Black frames: {black_count}/30")
                
                if valid_count >= 15:
                    print(f"    ✓ This backend/camera combo works! (Use index={camera_idx}, {backend_name})")
                elif valid_count > 0:
                    print(f"    ⚠ Intermittent - may need longer warmup")
                else:
                    print(f"    ❌ Does not work with this configuration")
                
                cap.release()
                time.sleep(0.3)
                
            except Exception as e:
                print(f"❌ Error: {e}")
                if cap:
                    try:
                        cap.release()
                    except:
                        pass

    print("\n" + "="*60)
    print("RECOMMENDATIONS:")
    print("="*60)
    print("\n1. Look above for any ✓ marked 'works!'")
    print("2. Use that camera index and backend in collect_data.py")
    print("3. If no working combo found:")
    print("   - Close other apps using camera (Zoom, Teams, Camera app)")
    print("   - Reconnect USB camera")
    print("   - Try different backends by editing dataset_collector.py")
    print()

if __name__ == '__main__':
    diagnose()
