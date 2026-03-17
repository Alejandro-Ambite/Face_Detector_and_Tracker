Just a few clarifications on some stuff in the algorithm:

What is a Haar Cascade?

OpenCV's Haar Cascades are pretrained adaboost algorithms to detect certain objects in images/videos using Haar features. Since these are pretrained, they are hardcoded into the xml, so you can't train these yourself, but you can make your own if you really want.

From Stack Overflow on detectMultiScale() function:
1. scaleFactor – Parameter specifying how much the image size is reduced at each image scale.
   Basically the scale factor is used to create your scale pyramid. In short, your model has a fixed size defined during training, which is visible in the xml. This means that this size of face is detected in the image if present. However, by rescaling the input image, you can resize a larger face to a smaller one, making it detectable by the algorithm.
   1.05 is a good possible value for this, which means you use a small step for resizing, i.e. reduce size by 5%, you increase the chance of a matching size with the model for detection is found. This also means that the algorithm works slower since it is more thorough. You may increase it to as much as 1.4 for faster detection, with the risk of missing some faces altogether.
2. minNeighbors – Parameter specifying how many neighbors each candidate rectangle should have to retain it.
   This parameter will affect the quality of the detected faces. Higher value results in less detections but with higher quality. 3~6 is a good value for it.
3. We didn't use minSize or maxSize but the same thread has info on them
