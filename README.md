Just a few clarifications on some stuff in the algorithm:

What is a Haar Cascade?

Haar Cascades are pretrained object detection models based on Haar-like features and the AdaBoost algorithm. OpenCV provides these models as XML files containing learned parameters. While you can train your own cascades, it’s time-consuming, so most people use the pretrained ones (e.g., for face detection).

From Stack Overflow on detectMultiScale() function:
1. scaleFactor – Determines how much the image is reduced at each step of the detection process.
   Since the model is trained on a fixed object size, the image is resized multiple times (creating a scale pyramid)     to detect objects at different sizes. Smaller values (e.g., 1.05) are more accurate but slower, while larger          values (e.g., 1.3–1.4) are faster but may miss objects
2. minNeighbors – Parameter specifying how many neighbors each candidate rectangle should have to retain it.
   This parameter will affect the quality of the detected faces. Higher value results in less detections but with        higher quality. 3~6 is a good value for it.
3. We didn't use minSize or maxSize they define the minimum and maximum object size to detect, helping filter out irrelevant detections.
4. Returns a list of bounding boxes (x, y, w, h) for each detected object, where (x, y) is the top-left corner and w, h are the width and height of the detection.
