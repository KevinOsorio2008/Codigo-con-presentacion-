# VISION POR COMPUTADORA PT.2

```
#ERROR APARTIR DEL CENTRO

import cv2
import numpy as np
import time
import math
import serial   



actual=time.time()
#Formula Error
'''
Error = meta-donde estoy
'''
mx=320
my=240
error_x=0
error_y=0
error_x_ant=0
error_y_ant=0
Kp=2
Kd=1
Ki=0.5
anterior=time.time()
integral_x=0
integral_y=0
L=15
r=5


PORT="COM8"
#
qr_detector = cv2.QRCodeDetector()
aruco_dict = cv2.aruco.getPredefinedDictionary(
    cv2.aruco.DICT_4X4_50
)
aruco_detector = cv2.aruco.ArucoDetector(aruco_dict)
cap = cv2.VideoCapture(0)
while True:
    ret, frame = cap.read()
    bt=serial.Serial(PORT, 115200, timeout=0.1, write_timeout=0.1)
    if not ret:
        if bt is not None:
            bt.close()
        break
    
    # --- QR Code Detection ---
    data, points, _ = qr_detector.detectAndDecode(frame)
    if points is not None:
        pts = points.reshape(4, 2)
        cx, cy = np.mean(pts, axis=0).astype(int)
        cv2.polylines(frame, [pts.astype(int)], True,
                      (0, 255, 0), 2)
        cv2.circle(frame, (cx, cy), 5, (0, 0, 255), -1)

        cv2.putText(frame, f"QR: ({cx}, {cy})",
                    (cx + 10, cy - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                    (0, 255, 0), 2)
    # --- ArUco Detection ---
    corners, ids, _ = aruco_detector.detectMarkers(frame)
    if ids is not None:
        cv2.aruco.drawDetectedMarkers(frame, corners, ids)
        for marker_id, corner in zip(ids.flatten(), corners):
            pts = corner.reshape(4, 2)
#Centro de mi ARUCO
            cx, cy = np.mean(pts, axis=0).astype(int)

            frente_x, frente_y = (pts[1]+pts[2])/2
            theta_actual = math.atan2((cy-frente_y),(cx-frente_x))
            cv2.line(frame, (int(frente_x),int(frente_y)),(cx,cy),(127,127,127), thickness=2, lineType=cv2.LINE_AA)
            cv2.putText(frame, f"theta ({theta_actual})",
                                    (0,80),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                                    (255, 0, 0), 2)



            #ERROR CON RESPECTO A EL CENTRO DE MI PANTALLA (MX,MY)
            error_x=mx-cx
            error_y=my-cy
            actual=time.time()
            dif_tiempo = actual - anterior
            anterior=actual


            #SACA EL TIEMPO TRANSCURRIDO
            derivada_x =(error_x - error_x_ant)/dif_tiempo
            derivada_y =(error_y - error_y_ant)/dif_tiempo
            error_y_ant= error_y
            error_x_ant= error_x


            #CALCULA LA INTEGRAL DEL ERROR
            integral_x= integral_x + error_x*dif_tiempo
            integral_y= integral_y + error_y*dif_tiempo


            #CALCULA LA VELOCIDAD LINEAL PARA MOVERME
            Vx=error_x*Kp + Kd * derivada_x + Ki * integral_x
            Vy=error_y*Kp + Kd * derivada_y + Ki * integral_y
            print(f"Vx: {Vx}, Vy: {Vy}")

            cv2.circle(frame, (cx, cy), 5,
                       (0, 0, 255), -1)
            cv2.line(frame, (mx,my),(cx,cy),(127,127,127), thickness=2, lineType=cv2.LINE_AA)
            cv2.putText(frame, f"ID {marker_id}: ({cx}, {cy})",
                        (cx + 10, cy + 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                        (255, 0, 0), 2)
            cv2.circle(frame, (mx, my), 5,
                                   (255, 255, 0), -1)

        cv2.putText(frame,f"E_x: {error_x},E_y: {error_y}",
                    (0,15), cv2.FONT_HERSHEY_SIMPLEX,1.0,(255, 255, 0), -2)

    cv2.imshow("QR + ArUco Detector", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break



#convertir a velocidad robot 
theta_deseado= math.atan2(Vy,Vx) 
dif_theta= theta_deseado - theta_actual
#pasar por un P
Kp_theta=1
V= math.hypot(Vx, Vy) #unidades de pixeles por segundo
w=Kp_theta*dif_theta 

wheel_left=(V -L*w)/r
wheel_right=(V +L*w)/r

if bt is not None:
    #crear mensaje
    mensaje = f"{wheel_left},{wheel_right}\n"
    bt.write(mensaje.encode("ascii"))



cv2.circle(frame, (mx, my), 5,
                       (0, 0, 255), -1)

cap.release()
bt.close()
cv2.destroyAllWindows()

```




## Explicacion del codigo 

### 1. Inicialización de parámetros

Se establecen las variables necesarias para calcular el error de posición y controlar el movimiento del robot.

Se define el centro de la pantalla mediante las coordenadas:

- `mx = 320`: coordenada horizontal del centro.
- `my = 240`: coordenada vertical del centro.

También se inicializan las variables del controlador PID:

- `Kp = 2`: constante proporcional.
- `Ki = 0.5`: constante integral.
- `Kd = 1`: constante derivativa.

Además, se definen las dimensiones utilizadas para el modelo cinemático del robot:

- `L = 15`: distancia entre las ruedas.
- `r = 5`: radio de las ruedas.

### 2. Inicialización de la cámara y comunicación

Se configura la cámara mediante `cv2.VideoCapture(0)` para capturar imágenes en tiempo real.

También se establece la comunicación serial mediante PySerial, utilizando el puerto COM8 y una velocidad de transmisión de 115200 baudios.

### 3. Detección de códigos QR

Se utiliza `cv2.QRCodeDetector()` para identificar códigos QR presentes en la imagen.

Cuando se detecta un código, se obtienen sus cuatro esquinas y se calcula su centro mediante el promedio de sus coordenadas.

Posteriormente, se dibuja su contorno y se muestra su posición en la imagen.

### 4. Detección de marcadores ArUco

Se configura un detector utilizando el diccionario `DICT_4X4_50`.

Mediante `aruco_detector.detectMarkers()` se identifican los marcadores ArUco presentes en la imagen.

Para cada marcador detectado, el programa obtiene sus esquinas y calcula las coordenadas de su centro:

- `cx`: posición horizontal.
- `cy`: posición vertical.

También se calcula su orientación angular (`theta_actual`) utilizando la función `math.atan2()` y la posición del borde frontal del marcador.

### 5. Cálculo del error de posición

El programa compara el centro del marcador ArUco con el centro de la pantalla.

Se utiliza la fórmula:

**Error = Posición deseada - Posición actual**

Las operaciones son:

- `error_x = mx - cx`
- `error_y = my - cy`

El resultado indica qué tan lejos se encuentra el marcador del centro de la imagen, tanto horizontal como verticalmente.

### 6. Controlador PID

Se implementa un controlador PID para calcular la respuesta de movimiento a partir del error de posición.

El controlador utiliza tres componentes:

**Proporcional (P):**

Calcula una respuesta en función del error actual.

**Integral (I):**

Acumula los errores anteriores a lo largo del tiempo para considerar desviaciones persistentes.

**Derivativo (D):**

Calcula la variación del error respecto al tiempo para considerar qué tan rápido está cambiando la posición.

Primero se calcula el tiempo transcurrido entre iteraciones (`dif_tiempo`).

Después se calculan las derivadas y las integrales de los errores horizontal y vertical.

Finalmente, se obtienen las velocidades:

- `Vx`: componente horizontal de la velocidad.
- `Vy`: componente vertical de la velocidad.

Ambas se calculan utilizando las constantes PID establecidas.

### 7. Conversión a velocidades del robot

Una vez obtenidas las velocidades horizontal y vertical, se realiza una transformación para convertirlas en velocidades lineales y angulares del robot.

Primero se calcula el ángulo deseado:

`theta_deseado = atan2(Vy, Vx)`

Después se obtiene la diferencia angular entre la orientación deseada y la orientación actual:

`dif_theta = theta_deseado - theta_actual`

Se calcula la velocidad lineal mediante la magnitud del vector de velocidad:

`V = hypot(Vx, Vy)`

También se calcula la velocidad angular:

`w = Kp_theta * dif_theta`

Finalmente, se utiliza el modelo cinemático de un robot diferencial para obtener las velocidades de las ruedas:

- `wheel_left`: velocidad de la rueda izquierda.
- `wheel_right`: velocidad de la rueda derecha.

### 8. Comunicación con el ESP32

Las velocidades calculadas se convierten en un mensaje de texto separado por comas.

El mensaje contiene la velocidad de la rueda izquierda y la velocidad de la rueda derecha.

Posteriormente, se transmite mediante comunicación serial al ESP32, donde puede utilizarse para controlar los motores del carrito.

### 9. Visualización y finalización

Durante la ejecución se muestra una ventana con la imagen de la cámara, los marcadores detectados, sus centros, la orientación y los errores de posición.

También se imprimen las velocidades calculadas en la terminal.

Al presionar la tecla `q`, se finaliza la captura, se cierra la comunicación serial y se liberan los recursos utilizados.

## Variables principales

| Variable | Función |
|---|---|
| `mx`, `my` | Centro de la pantalla. |
| `cx`, `cy` | Centro del marcador ArUco. |
| `error_x`, `error_y` | Error de posición. |
| `Kp`, `Ki`, `Kd` | Constantes del controlador PID. |
| `Vx`, `Vy` | Componentes de velocidad calculadas. |
| `theta_actual` | Orientación actual del robot. |
| `theta_deseado` | Orientación hacia el objetivo. |
| `V` | Velocidad lineal calculada. |
| `w` | Velocidad angular calculada. |
| `wheel_left` | Velocidad de la rueda izquierda. |
| `wheel_right` | Velocidad de la rueda derecha. |

## Objetivo dentro del proyecto de robótica

Este programa representa la parte de procesamiento de visión artificial y control de movimiento del carrito.

Su función es identificar la posición y orientación del marcador ArUco, calcular la diferencia respecto al centro de la imagen y generar las velocidades correspondientes para las ruedas.

De esta manera, se busca implementar un sistema de seguimiento autónomo que permita al carrito ajustar su movimiento de acuerdo con la posición detectada por la cámara.