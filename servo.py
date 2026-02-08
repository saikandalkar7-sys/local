import cv2
import numpy as np
import serial
import time

# Arduino connection
arduino = serial.Serial('COM3', 9600)
time.sleep(2)

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape

    # Convert to HSV
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # Skin color range (adjust if needed)
    lower = np.array([0, 20, 70])
    upper = np.array([20, 255, 255])

    mask = cv2.inRange(hsv, lower, upper)

    # Noise removal
    mask = cv2.GaussianBlur(mask, (5, 5), 0)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if contours:
        cnt = max(contours, key=cv2.contourArea)
        area = cv2.contourArea(cnt)

        if area > 3000:  # hand detected
            x, y, wc, hc = cv2.boundingRect(cnt)
            cx = x + wc // 2

            cv2.rectangle(frame, (x, y), (x + wc, y + hc), (0, 255, 0), 2)
            cv2.circle(frame, (cx, y + hc // 2), 5, (0, 0, 255), -1)

            if cx < w // 3:
                arduino.write(b'L')
                cv2.putText(frame, "LEFT", (50, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

            elif cx > 2 * w // 3:
                arduino.write(b'R')
                cv2.putText(frame, "RIGHT", (50, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            else:
                arduino.write(b'C')
                cv2.putText(frame, "CENTER", (50, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)

    cv2.imshow("Hand Direction Control", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
