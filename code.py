import cv2
import numpy as np
import serial
import math
import time
 
# ==========================================
# 1. CONFIGURACION
# ==========================================
 
CAMARA = 1  # Cambia a 1 si usas una webcam externa
 
# CAMBIA COM5 por el puerto Bluetooth de tu ESP32
PUERTO_COM = "COM9"
BAUDIOS = 115200
 
ID_ROBOT = 67
 
# Medidas del carrito
RADIO_RUEDA = 3.25
MITAD_DISTANCIA_RUEDAS = 5.25

#Velocidad
VELOCIDAD_MAXIMA = 10.0
VELOCIDAD_LINEAL_MAX = 14.0

#Control
KP_DISTANCIA = 0.20
KP_ANGULO = 0.8
 
# Distancias en pixeles
DISTANCIA_ALINEACION = 12
DISTANCIA_META = 40
DISTANCIA_APROXIMACION = 30
 
# ACTIVAR MOTORES
ENABLE_MOTORS = True
 
# ==========================================
# 2. VARIABLES
# ==========================================
 
objetivo = None
conexion = None

estado_control = "ACERCANDOSE"
 
# ==========================================
# 3. FUNCIONES
# ==========================================
 
def limitar(valor, minimo, maximo):
    return max(minimo, min(valor, maximo))
 
 
def normalizar_angulo(angulo):
    while angulo > math.pi:
        angulo -= 2 * math.pi
 
    while angulo < -math.pi:
        angulo += 2 * math.pi
 
    return angulo
 
 
def enviar_motores(izquierda, derecha):
 
    if ENABLE_MOTORS and conexion is not None:
        mensaje = f"{izquierda:.2f},{derecha:.2f}\n"
        conexion.write(mensaje.encode())
 
 
def detener():
    enviar_motores(0, 0)
 
 
def calcular_velocidades(distancia, error_angulo):

    # Calcular velocidad lineal
    velocidad = KP_DISTANCIA * distancia

    velocidad = limitar(
        velocidad, 0, VELOCIDAD_LINEAL_MAX
    )

    # Si esta muy desviado, primero debe girar
    if abs(error_angulo) > 0.65:
        velocidad = 0

    else:
        # Reducir velocidad cuando no esta bien alineado
        velocidad = velocidad * max(
            0.25, math.cos(error_angulo)
        )

    # Control angular
    omega = KP_ANGULO * error_angulo

    omega = limitar(omega, -2.0, 2.0)

    # Evitar correcciones demasiado pequeñas
    if abs(error_angulo) < 0.04:
        omega = 0

    izquierda = (
        velocidad - omega * MITAD_DISTANCIA_RUEDAS
    ) / RADIO_RUEDA

    derecha = (
        velocidad + omega * MITAD_DISTANCIA_RUEDAS
    ) / RADIO_RUEDA

    izquierda = limitar(
        izquierda, -VELOCIDAD_MAXIMA, VELOCIDAD_MAXIMA
    )

    derecha = limitar(
        derecha, -VELOCIDAD_MAXIMA, VELOCIDAD_MAXIMA
    )

    return izquierda, derecha
 
 
# ==========================================
# 4. DETECCION DE PELOTA VERDE
# ==========================================
 
def detectar_pelota(frame):
 
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
 
    verde_min = np.array([35, 40, 40], dtype=np.uint8)

    verde_max = np.array([105, 255, 255], dtype=np.uint8)
 
    mascara = cv2.inRange(
        hsv, verde_min, verde_max
    )
 
    kernel = np.ones((5, 5), np.uint8)
 
    mascara = cv2.morphologyEx(
        mascara, cv2.MORPH_OPEN, kernel
    )
 
    mascara = cv2.morphologyEx(
        mascara, cv2.MORPH_CLOSE, kernel
    )
 
    contornos, _ = cv2.findContours(
        mascara,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )
 
    pelota = None
    area_mayor = 300
 
    for contorno in contornos:
 
        area = cv2.contourArea(contorno)
 
        if area > area_mayor:
 
            M = cv2.moments(contorno)
 
            if M["m00"] != 0:
 
                x = int(M["m10"] / M["m00"])
                y = int(M["m01"] / M["m00"])
 
                pelota = (x, y)
                area_mayor = area
 
    return pelota, mascara
 
 
# ==========================================
# 5. DETECCION DEL ARUCO
# ==========================================
 
diccionario = cv2.aruco.getPredefinedDictionary(
    cv2.aruco.DICT_6X6_250
)
 
parametros = cv2.aruco.DetectorParameters()
 
detector = cv2.aruco.ArucoDetector(
    diccionario, parametros
)
 
 
def detectar_robot(frame):
 
    gris = cv2.cvtColor(
        frame, cv2.COLOR_BGR2GRAY
    )
 
    esquinas, ids, _ = detector.detectMarkers(gris)
 
    if ids is None:
        return None
 
    for i, identificador in enumerate(ids.flatten()):
 
        if identificador == ID_ROBOT:
 
            puntos = esquinas[i][0]
 
            centro_x = int(np.mean(puntos[:, 0]))
            centro_y = int(np.mean(puntos[:, 1]))
 
            arriba_x = (
                puntos[0][0] + puntos[1][0]
            ) / 2
 
            arriba_y = (
                puntos[0][1] + puntos[1][1]
            ) / 2
 
            dx = arriba_x - centro_x
            dy = centro_y - arriba_y
 
            theta = math.atan2(dy, dx)
 
            return (
                centro_x,
                centro_y,
                theta,
                puntos
            )
 
    return None
 
 
# ==========================================
# 6. SELECCION DE PORTERIA
# ==========================================
 
def clic_meta(event, x, y, flags, param):

    global objetivo
    global estado_control

    if event == cv2.EVENT_LBUTTONDOWN:

        objetivo = (x, y)

        estado_control = "ACERCANDOSE"

        print("Porteria seleccionada:", objetivo)
 
# ==========================================
# 7. CONEXION BLUETOOTH
# ==========================================
 
if ENABLE_MOTORS:
 
    try:
 
        conexion = serial.Serial(
            PUERTO_COM,
            BAUDIOS,
            timeout=0.05,
            write_timeout=0.05
        )
 
        time.sleep(2)
 
        print("Bluetooth conectado correctamente.")
 
    except serial.SerialException as error:
 
        print("Error de Bluetooth:", error)
 
        print("Revisa el puerto COM.")
 
        raise SystemExit
 
 
# ==========================================
# 8. INICIAR CAMARA
# ==========================================
 
camara = cv2.VideoCapture(CAMARA, cv2.CAP_DSHOW)
 
if not camara.isOpened():
 
    print("No se pudo abrir la camara.")
 
    if conexion is not None:
        conexion.close()
 
    raise SystemExit
 
 
cv2.namedWindow("Carrito autonomo")
 
cv2.setMouseCallback(
    "Carrito autonomo", clic_meta
)
 
print("Camara iniciada.")
print("Selecciona la porteria con un clic.")
print("Presiona Q para salir.")
print("Presiona R para borrar la porteria.")
 
 
# ==========================================
# 9. BUCLE PRINCIPAL
# ==========================================
 
try:
 
    while True:
 
        correcto, frame = camara.read()
 
        if not correcto:
 
            detener()
            continue
 
        pelota, mascara = detectar_pelota(frame)
 
        robot = detectar_robot(frame)
 
        # Mostrar pelota
        if pelota is not None:
 
            cv2.circle(
                frame, pelota, 8,
                (0, 255, 0), -1
            )
 
            cv2.putText(
                frame, "PELOTA",
                (pelota[0] + 10, pelota[1]),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6, (0, 255, 0), 2
            )
 
        # Mostrar porteria
        if objetivo is not None:
 
            cv2.circle(
                frame, objetivo, 10,
                (255, 0, 0), -1
            )
 
            cv2.putText(
                frame, "PORTERIA",
                (objetivo[0] + 10, objetivo[1]),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6, (255, 0, 0), 2
            )
 
        # Mostrar robot
        if robot is not None:
 
            rx, ry, theta, puntos = robot
 
            cv2.polylines(
                frame,
                [puntos.astype(np.int32)],
                True,
                (255, 255, 0),
                2
            )
 
            cv2.circle(
                frame, (rx, ry), 6,
                (255, 255, 0), -1
            )
 
            frente_x = int(
                rx + 35 * math.cos(theta)
            )
 
            frente_y = int(
                ry - 35 * math.sin(theta)
            )
 
            cv2.arrowedLine(
                frame,
                (rx, ry),
                (frente_x, frente_y),
                (255, 255, 0),
                3
            )
 
            cv2.putText(
                frame, f"ID {ID_ROBOT}",
                (rx + 10, ry - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6, (255, 255, 0), 2
            )
 
        # ==================================
        # CONTROL AUTONOMO POR ESTADOS
        # ==================================

        if (
            robot is not None
            and pelota is not None
            and objetivo is not None
        ):

            rx, ry, theta, puntos = robot

            bx, by = pelota

            gx, gy = objetivo

            # Vector desde pelota hasta porteria
            dx = gx - bx
            dy = by - gy

            distancia_meta = math.hypot(dx, dy)

            if distancia_meta < DISTANCIA_META:

                detener()

                estado_control = "PELOTA EN META"

            else:

                # Direccion hacia la porteria
                ux = dx / distancia_meta
                uy = dy / distancia_meta

                # Punto detras de la pelota
                punto_acercamiento = (
                    int(bx - ux * DISTANCIA_APROXIMACION),
                    int(by + uy * DISTANCIA_APROXIMACION)
                )

                distancia_acercamiento = math.hypot(
                    punto_acercamiento[0] - rx,
                    punto_acercamiento[1] - ry
                )

                # Angulo hacia el punto de acercamiento
                angulo_acercamiento = math.atan2(
                    -(punto_acercamiento[1] - ry),
                    punto_acercamiento[0] - rx
                )

                # Angulo hacia la porteria
                angulo_porteria = math.atan2(dy, dx)

                if estado_control == "ACERCANDOSE":

                    error = normalizar_angulo(
                        angulo_acercamiento - theta
                    )

                    if distancia_acercamiento < 25:

                        detener()

                        estado_control = "ALINEANDOSE"

                    else:

                        izquierda, derecha = calcular_velocidades(
                            distancia_acercamiento, error
                        )

                        enviar_motores(izquierda, derecha)

                    print(
                      "ESTADO:", estado_control,
                     "ERROR:", round(error, 3),
                     "THETA:", round(theta, 3),
                     "IZQUIERDA:", round(izquierda, 2) if abs(error) >= 0.20 else 0,
                      "DERECHA:", round(derecha, 2) if abs(error) >= 0.20 else 0
)    

                elif estado_control == "ALINEANDOSE":

                    error = normalizar_angulo(
                        angulo_porteria - theta
                    )

                    if abs(error) < 0.20:

                        detener()

                        estado_control = "EMPUJANDO"

                    else:

                        izquierda, derecha = calcular_velocidades(
                            0, error
                        )

                        enviar_motores(izquierda, derecha)

                elif estado_control == "EMPUJANDO":

                    error = normalizar_angulo(
                        angulo_porteria - theta
                    )

                    izquierda, derecha = calcular_velocidades(
                        50, error
                    )

                    enviar_motores(izquierda, derecha)

                elif estado_control == "PELOTA EN META":

                    detener()

                # Dibujar punto de acercamiento
                cv2.circle(
                    frame,
                    punto_acercamiento,
                    8,
                    (0, 165, 255),
                    -1
                )
        if estado_control is not None:
            cv2.putText(
                frame,
                estado_control,
                (20, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 255),
                2
            )

        else:

            detener()

            cv2.putText(
                frame,
                "ESPERANDO DETECCIONES",
                (20, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 0, 255),
                2
            )
        cv2.imshow(
            "Carrito autonomo", frame
        )    
 
        cv2.imshow(
            "Mascara verde", mascara
        )
 
        tecla = cv2.waitKey(1) & 0xFF
 
        if tecla == ord('q'):
            break
 
        if tecla == ord('r'):
 
            objetivo = None
            estado_control = "ACERCANDOSE"
            detener()
 
finally:
 
    detener()
 
    camara.release()
 
    cv2.destroyAllWindows()
 
    if conexion is not None:
        conexion.close()
 
    print("Programa finalizado.")