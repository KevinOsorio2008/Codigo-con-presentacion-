# Mecanismos 
## Conociendo los conceptos basicos de los mecanismos
### Palanca
Las palancas son la maquina mas vieja y sirven para transmitir fuerza y desplazamiento. Su formula es la siguiente:

$$
\boxed{F_1 \cdot D_1 = F_2 \cdot D_2}
$$

en donde: 
- $F_1$ = fuerza aplicada en el primer lado
- $D_1$ = Distancia desde el punto de apoyo hasta donde se aplica $F_1$

- $F_2$ = Fuerza aplicada en el segundo lado
- $D_2$ = Distancia desde el punto de apoyo hasta donde se aplica $F_2$

**Por ejemplo** 
$$
\boxed{10N \cdot 2M = 20N \cdot 1M}
$$
En ambos lados se produce la misma fuerza de 20N.

## Biela-Manivela
La principal caracteristica de este mecanismo es que convierte el movimiento lineal en rotatorio. Se forma por tres partes las cuales son :
- Manivela : Brazo que gira alrededor de un eje fijo. 
- Biela : Es una barra rigida que une tanto la manivela como el piston.
- Piston : Se desliza de forma recta dentro de un piston.  

El mecanismo sirve cuando el piston empuja lo cual hace que la biela esa fuerza de manera lineal hacia la manivela que gira.

## Relacion de transmisión
La siguiente formula es importante para el tema de **engranes** el cual es la siguiente:

$i = \frac{Z_2}{Z_1}= \frac{W entrada}{Wsalida} = \frac{T salida}{T entrada}$

En donde :
- i > 1: reducción : Menos velocidad pero mas par
- i < 1: multiplicación : Mas velocidad pero menos par
La relacion de transmision es clave en caja de cambios , diferencial y todo aquello que tenga engranes.

A continuacion se muestran los tipos de engranes
![Imagen de engranes](../stuff/recursos/imgs/ENGRANES.jpeg)

El cual se reparten en los diferentes tipos de engranes :

| Estacion  | ¿Que transforma? | Relacion estimada |Reversible o autobloqueante| Donde lo has visto en la vida real?   |¿Dónde serviría en el carro o en un proyecto tuyo?|
|-----------:|:----- |-------:|:---------:|-------:|----|
|  Bevel|Cambio de eje a 90° con dientes rectos en forma de cono   |  i = Z₂/Z₁ (cuenta dientes de piñón y corona) | Reversible |Se ven en los diferenciales de autos o tambien en talaros de mano |Cambia la dirección de transmisión del movimiento, normalmente 90°|
| Cycloidal drive | Velocidad y par: gran reducción en poco espacio y poco backlash    |cuenta vueltas de entrada por cada una de salida |  Autobloqueante |Se usan en robots indutriales o tambien en reductores de alta precision de maquinas CNC|Reduce la velocidad de giro y permite aumentar el torque.    |
|  Intermittent|Continuo a intermitente: la entrada gira sin parar y la salida avanza con pausas|depende de los dientes y de las pausas por vuelta | No es autobloqueante |se encuentran en mecanismos de avance de algunas impresoras y máquinas de etiquetado.|Produce movimiento por intervalos: avanza, se detiene y vuelve a avanzar.| 
|  Universal Joint|Cambio de eje: transmite giro entre ejes con ángulo; la salida acelera y desacelera dos veces por vuelta|1:1 en promedio, con fluctuación|Reversible |Está en la flecha cardán de los autos con tracción trasera, en camiones y en maquinaria agrícola.|Transmite rotación entre dos ejes que no están perfectamente alineados.| 
|  Differential| Reparte un giro de entrada en dos salidas con distinta velocidad y el mismo par |Corona-piñón ≈ 3:1 a 4:1; satélites 1:1|Reversible |Está en prácticamente todos los autos, y también en los ejes de camiones y tractores.|Distribuye el movimiento entre dos ruedas y permite que giren a velocidades diferentes.| 
|  Internal|Velocidad y par: reducción compacta con ejes en el mismo centro|i = 1 + Z_corona / Z_solar.|Reversible | Se usa en cajas de cambios automáticas, atornilladores eléctricos | Permite conseguir reducciones de velocidad en un espacio compacto.   | 
|  Spiral|Cambio de eje a 90° con dientes en espiral |i = Z₂/Z₁  |Reversible |Se ven en cajas de engranes de maquinaria pesada y en mecanismos de relojería.  |Permite obtener grandes reducciones de velocidad.| 
|  Worm and wormwheel| Cambio de eje a 90° con reducción muy grande en una sola etapa |i = Z_rueda / entradas del tornillo|Autobloqueante|Está en elevadores de ventanas de autos, portones eléctricos|Permite obtener grandes reducciones de velocidad.| 
|  Geneva| Continuo a intermitente: cada vuelta de la entrada mueve la salida un paso fijo|No es constante. Con 4 ranuras, una vuelta completa de la manivela avanza una cuarta parte de vuelta.|No autobloqueante  |Se usa en relojes mecánicos (para el avance de la cuerda de las manecillas) y en proyectores de película.|Transforma un giro continuo en movimientos por pasos.    | 
|  Shutter| Continuo a intermitente: una entrada mueve varias láminas sincronizadas|No es constante. Depende de la forma de las hojas y de su posición. |Reversible| Se encuentra en algunos sistemas de valvulas|se podria diseñar una compuerta que abra y cierre para controlar la entrada de la pelota al carrito.    | 