

import cv2

for i in range(4):

    camara = cv2.VideoCapture(i)

    if camara.isOpened():

        correcto, frame = camara.read()

        if correcto:
            print("Camara encontrada:", i)

            cv2.imshow("Prueba de camara", frame)
            cv2.waitKey(0)

        else:
            print("Camara", i, "abre pero no muestra imagen")

        camara.release()

cv2.destroyAllWindows()
