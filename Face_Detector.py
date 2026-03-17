###  Face Detector

import cv2

# Open the default camera
cap = cv2.VideoCapture(0)
face_cascade = cv2.CascadeClassifier(
    "/Users/alex/Downloads/haarcascade_frontalface_default.xml"
)


while True:
    ret, frame = cap.read()

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5) # 1.3 is the scale factor and 5 is the minimum # of "face rectangle" neighbors needed to say it is a face
    for (x, y, w, h) in faces:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 5)
            # frame, boundary coordinates for rectangle, rectangle color, and rectangle width
        roi_color = frame[y:y+h, x:x+w]

    small_frame = cv2.resize(frame, (640, 360), interpolation=cv2.INTER_AREA)

    # flipped_frame = cv2.flip(small_frame, 1)

    # Display the captured frame
    cv2.imshow('Flipped Video', small_frame)

    # Press 'q' to exit the loop
    if cv2.waitKey(1) == ord('q'):
        break

# Release the capture and writer objects
cap.release()
cv2.destroyAllWindows()