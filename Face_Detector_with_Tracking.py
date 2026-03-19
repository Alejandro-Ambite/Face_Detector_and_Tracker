### Face Detector w/ Tracker
import cv2
import serial
import time

arduinoData = serial.Serial('/dev/cu.usbserial-110', 9600) #Change this based on your serial port
time.sleep(2)  # give Arduino time to reset

frame_send_counter = 0
send_every_n_frames = 3

def send_coordinates_to_arduino(x, y):
    # Convert the coordinates to a string and send it to Arduino
    coordinates = f"{x},{y}\n"
    arduinoData.write(coordinates.encode())
    # print(f"X{x}Y{y}\n")


# Wrapper for multiple builds of OpenCV (have different ways of calling TrackerKFC) or different trackers
def make_tracker():
    return cv2.TrackerKCF_create()

# Open default camera
cap = cv2.VideoCapture(0)

# Lower Resolution for Faster Performance
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

# Open the default camera
face_cascade = cv2.CascadeClassifier(
    "/Users/alex/Documents/USC/Clubs/Personal_Projects/Arduino_Laser_Face_Tracker/haarcascade_frontalface_default.xml"
)

detect_every_x_frames = 10

# Create an uninitialized tracker instance (we'll recreate before each init)
tracker = make_tracker()
tracking = False        # flag: have we initialized the tracker?
detect_counter = 1      # counts frames since last detection attempt (used when not tracking)
init_frame_shape = None  # will store the frame shape used for initialization

# Re-init cooldown controls (prevents hammering init/update after a loss)
reinit_cooldown_frames = 6
reinit_counter = 0

# --- Main loop ---
while True:
    ret, frame = cap.read()
    if not ret:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Only run the detector if we're not currently tracking to save CPU
    if not tracking:
        detect_counter += 1
        # run detection on the first frame (detect_counter == 1) or every Nth frame
        if detect_counter % detect_every_x_frames == 0:
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)  # DetectMultiScale(frame, scale factor, how many neighbors each candidate rectangle should have to retain it)
            for (fx, fy, fw, fh) in faces:
                cv2.rectangle(frame, (fx, fy), (fx + fw, fy + fh), (255, 0, 0), 2)
                cv2.circle(frame, center=(int(fx + fw/2), int(fy + fh/2)), radius=10, color=(0, 255, 0), thickness=2)

            if len(faces) > 0:
                # choose the largest face to initialize (more stable if many detections)
                x, y, w, h = max(faces, key=lambda r: r[2] * r[3])
                init_bbox = (int(x), int(y), int(w), int(h))

                # optionally shrink the bbox slightly to make it tighter for KCF
                shrink_factor = 0.9
                cx = init_bbox[0] + init_bbox[2] / 2
                cy = init_bbox[1] + init_bbox[3] / 2
                sw = max(10, int(init_bbox[2] * shrink_factor))
                sh = max(10, int(init_bbox[3] * shrink_factor))
                sx = int(cx - sw / 2)
                sy = int(cy - sh / 2)
                init_bbox = (sx, sy, sw, sh)

                # create a fresh tracker instance before init (avoids corrupted internal state)
                tracker = make_tracker()
                try:
                    init_ok = tracker.init(frame, init_bbox)
                except Exception as e:
                    init_ok = False
                    # print(f"[init] tracker.init() exception: {e}")
                # print(f"[init] init_ok={init_ok}, init_bbox={init_bbox}, frame_shape={frame.shape}")

                # OpenCV's tracker.init may return None on this build; treat None as success
                if init_ok is False:
                    tracking = False
                    # print("[init] Tracker reported failure (False). Will retry later.")
                else:
                    tracking = True
                    init_frame_shape = frame.shape
                    detect_counter = 0
                    reinit_counter = 0
                    # print("[init] Tracker initialized — entering tracking mode.")
    else:
        # Before calling update, ensure frame shape matches the one used at init
        if init_frame_shape is not None and frame.shape != init_frame_shape:
            # print(f"[warn] frame.shape changed {init_frame_shape} -> {frame.shape}; resetting tracker")
            tracking = False
            detect_counter = 0
            reinit_counter = 0
        else:
            try:
                track_ok, bbox = tracker.update(frame)
            except Exception as e:
                # print(f"[error] tracker.update() raised: {e}; resetting tracker")
                tracking = False
                detect_counter = 0
                track_ok = False
                bbox = (0, 0, 0, 0)
            # print(f"[track] track_ok={track_ok}, bbox={bbox}")

            if track_ok:
                # convert floats -> ints and clamp inside frame bounds
                x, y, w, h = bbox
                x, y, w, h = int(x), int(y), int(w), int(h)
                h_frame, w_frame = frame.shape[:2]
                x = max(0, min(x, w_frame - 1))
                y = max(0, min(y, h_frame - 1))
                w = max(1, min(w, w_frame - x))
                h = max(1, min(h, h_frame - y))
                center_x = x + w/2
                center_y = y + h/2
                servo_x = int((center_x/w_frame) * 180)
                servo_y = int((center_y/h_frame) * 180)

                # Clamp possible servo motor x,y values (0, 180)
                servo_x = max(0, min(servo_x, 180))
                servo_y = max(0, min(servo_y, 180))

                # Send coordinates to arduino every 3 frames or 10 updates per sec
                frame_send_counter += 1
                if frame_send_counter % send_every_n_frames == 0:
                    send_coordinates_to_arduino(servo_x, servo_y)

                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                cv2.circle(frame, center=(int(x + w/2), int(y + h/2)), radius=10, color=(0, 255, 0), thickness=2)

                cv2.putText(frame, "TRACKING", (x, max(20, y - 10)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                # reset reinit cooldown (we're healthy)
                reinit_counter = 0
            else:
                # immediate visible feedback
                # print("[info] track lost — attempting immediate re-detect (subject to cooldown)")
                cv2.putText(frame, "TRACKING LOST - re-detecting...", (20, 40),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                tracking = False
                detect_counter = 0

                # immediate detection attempt, but only if cooldown expired
                if reinit_counter <= 0:
                    faces = face_cascade.detectMultiScale(gray, 1.3, 5)
                    for (fx, fy, fw, fh) in faces:
                        cv2.rectangle(frame, (fx, fy), (fx + fw, fy + fh), (0, 0, 255), 2)
                        cv2.circle(frame, center=(int(fx + fw/2), int(fy + fh/2)), radius=50, color=(0, 255, 0), thickness=2)

                    if len(faces) > 0:
                        # choose the largest detected face
                        x, y, w, h = max(faces, key=lambda r: r[2] * r[3])
                        init_bbox = (int(x), int(y), int(w), int(h))

                        # Shrink to make the bbox tighter for KCF
                        shrink_factor = 0.9
                        cx = init_bbox[0] + init_bbox[2] / 2
                        cy = init_bbox[1] + init_bbox[3] / 2
                        sw = max(10, int(init_bbox[2] * shrink_factor))
                        sh = max(10, int(init_bbox[3] * shrink_factor))
                        sx = int(cx - sw / 2)
                        sy = int(cy - sh / 2)
                        init_bbox = (sx, sy, sw, sh)

                        # create a fresh tracker instance before init-after-loss
                        tracker = make_tracker()
                        try:
                            init_ok = tracker.init(frame, init_bbox)
                        except Exception as e:
                            init_ok = False
                            # print(f"[init-after-loss] tracker.init() exception: {e}")
                        # print(f"[init-after-loss] init_ok={init_ok}, bbox={init_bbox}, frame_shape={frame.shape}")

                        if init_ok is False:
                            tracking = False
                            # start short cooldown to avoid immediate repeated inits
                            reinit_counter = reinit_cooldown_frames
                        else:
                            tracking = True
                            init_frame_shape = frame.shape
                            detect_counter = 0
                            reinit_counter = 0
                            # print("[init-after-loss] Tracker initialized — entering tracking mode.")
                    else:
                        # no face found this immediate attempt -> start cooldown
                        reinit_counter = reinit_cooldown_frames
                else:
                    # cooldown active: decrement and wait for next chance
                    reinit_counter -= 1

    # Display tracker type on frame
    cv2.putText(frame, 'KCF' + " Tracker", (100, 20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.75, (50, 170, 50), 2)

    # Resize for display (you draw on `frame` before resizing; that's fine)
    small_frame = cv2.resize(frame, (640, 360), interpolation=cv2.INTER_AREA)

    # Display the captured frame
    cv2.imshow('Video', small_frame)

    # Press 'q' to exit the loop
    if cv2.waitKey(1) == ord('q'):
        break

# Release the capture objects
cap.release()
cv2.destroyAllWindows()
