# VISION POR COMPUTADORA 
El codigo es el siguiente :
```
# Detección de color azul con la cámara
# Pasos: desenfoque -> HSV -> máscara -> limpiar ruido -> contornos -> centro
import cv2
import numpy as np
 
camara = cv2.VideoCapture(0)
if not camara.isOpened():
    raise RuntimeError("No se pudo abrir la cámara")
 
# Rango del color azul en HSV (en OpenCV H va de 0 a 179)
azul_min = np.array([95, 80, 50], dtype=np.uint8)
azul_max = np.array([130, 255, 255], dtype=np.uint8)
 
# Filtro para quitar manchitas y rellenar huecos
filtro = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
 
# Área mínima para ignorar objetos muy chiquitos
area_minima = 1000
 
while True:
    ret, imagen = camara.read()
    if not ret:
        break
 
    # Quito ruido y paso a HSV
    suave = cv2.medianBlur(imagen, 9)
    hsv = cv2.cvtColor(suave, cv2.COLOR_BGR2HSV)
 
    # Dejo solo lo que sea azul
    mascara = cv2.inRange(hsv, azul_min, azul_max)
 
    # Abrir quita puntitos de ruido, cerrar rellena huecos
    mascara = cv2.morphologyEx(mascara, cv2.MORPH_OPEN, filtro, iterations=1)
    mascara = cv2.morphologyEx(mascara, cv2.MORPH_CLOSE, filtro, iterations=2)
 
    # Imagen donde solo se ve lo azul
    resultado = cv2.bitwise_and(imagen, imagen, mask=mascara)
 
    # Busco los contornos de lo que quedó
    contornos, _ = cv2.findContours(mascara, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
 
    for cont in contornos:
        if cv2.contourArea(cont) < area_minima:
            continue
 
        # Dibujo el contorno
        cv2.drawContours(resultado, [cont], -1, (0, 255, 0), 2)
 
        # Rectángulo que rodea el objeto
        x, y, ancho, alto = cv2.boundingRect(cont)
        cv2.rectangle(resultado, (x, y), (x + ancho, y + alto), (0, 0, 255), 2)
 
        # Centro del objeto con momentos
        m = cv2.moments(cont)
        if m["m00"] != 0:
            centro_x = int(m["m10"] / m["m00"])
            centro_y = int(m["m01"] / m["m00"])
            cv2.circle(resultado, (centro_x, centro_y), 8, (255, 255, 0), -1)
            print("Centro:", centro_x, centro_y)
 
    cv2.imshow("Camara", imagen)
    cv2.imshow("Color azul detectado", resultado)
 
    # Con la tecla q se cierra
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
 
camara.release()
cv2.destroyAllWindows()
```
## Funcionamiento del programa

El programa se divide en las siguientes etapas:

### 1. Inicialización de la cámara

Se utiliza `cv2.VideoCapture(0)` para activar la cámara principal del equipo.

Posteriormente, se verifica que la cámara esté funcionando correctamente. Si no se puede abrir, el programa muestra un error.

### 2. Configuración del rango de color azul

Se establecen dos arreglos que definen el rango de color azul que el programa debe detectar:

- `azul_min`: valor mínimo del rango HSV.
- `azul_max`: valor máximo del rango HSV.

Se utiliza el espacio de color HSV (Matiz, Saturación y Valor), ya que permite identificar colores de una manera más práctica que el espacio BGR.

### 3. Reducción de ruido

Se aplica un filtro `medianBlur` con un tamaño de 9 para reducir pequeñas variaciones y ruido en la imagen.

Después, se convierte la imagen del espacio BGR a HSV mediante `cv2.cvtColor()`.

### 4. Creación de la máscara

Se utiliza `cv2.inRange()` para identificar los píxeles que se encuentran dentro del rango de color azul establecido.

El resultado es una imagen binaria donde los píxeles azules aparecen en blanco y el resto en negro.

### 5. Limpieza de la máscara

Se aplican dos operaciones morfológicas:

- **MORPH_OPEN:** elimina pequeños puntos de ruido.
- **MORPH_CLOSE:** rellena pequeños huecos dentro de los objetos detectados.

Para estas operaciones se utiliza un elemento estructurante elíptico de 9 × 9 píxeles.

### 6. Detección de contornos

Mediante `cv2.findContours()` se identifican los contornos de los objetos presentes en la máscara.

Se establece un área mínima de 1000 píxeles para ignorar objetos demasiado pequeños y evitar detecciones innecesarias.

### 7. Localización del objeto

Para cada objeto válido se realizan tres acciones:

- Se dibuja su contorno en color verde.
- Se dibuja un rectángulo rojo que delimita el objeto.
- Se calcula su centro utilizando los momentos del contorno.

Las coordenadas del centro se calculan mediante:

- `centro_x = m["m10"] / m["m00"]`
- `centro_y = m["m01"] / m["m00"]`

Finalmente, se dibuja un círculo en el centro del objeto y se imprimen sus coordenadas en la terminal.

### 8. Visualización y cierre

El programa muestra dos ventanas:

- **Cámara:** imagen original capturada.
- **Color azul detectado:** imagen procesada con los objetos identificados.

Para finalizar el programa se presiona la tecla `q`. Después, se libera la cámara y se cierran las ventanas.


## Resultado esperado

Al ejecutar el programa, la cámara detectará los objetos que se encuentren dentro del rango de color azul configurado.

El sistema identificará su posición, dibujará los elementos visuales correspondientes y mostrará las coordenadas de su centro en tiempo real.

## Aplicación en el proyecto

Este código funciona como una base para implementar sistemas de seguimiento de objetos mediante visión artificial.

La información obtenida, especialmente las coordenadas del centro del objeto, puede utilizarse posteriormente para calcular su posición respecto a la cámara y desarrollar sistemas de seguimiento y control de movimiento para un robot móvil.

