# Historias de Usuario

## HU-01: Jugar contra la máquina
Como jugador, quiero jugar solo contra la máquina para intentar adivinar su número en máximo 10 intentos.

### Criterios de aceptación
- Dado que ingreso mi nombre y elijo "Jugar contra la máquina", cuando inicia la partida, entonces el sistema crea un número secreto válido de 4 cifras sin repetir.
- Dado que hago un intento válido, cuando el servidor evalúa el intento, entonces debo recibir picas y fijas.
- Dado que adivino el número, cuando obtengo 4 fijas, entonces la partida termina y se muestra que gané.
- Dado que alcanzo 10 intentos sin adivinar, cuando se consume el último intento, entonces la partida termina y se informa derrota.

## HU-02: Crear sala para jugar contra otro usuario
Como jugador, quiero crear una sala de 8 dígitos para jugar con un amigo.

### Criterios de aceptación
- Dado que ingreso mi nombre y creo sala, cuando el servidor procesa la solicitud, entonces genera un código de sala de 8 dígitos.
- Dado que una sala ya tiene dos jugadores, cuando un tercero intenta unirse, entonces el sistema lo rechaza.
- Dado que dos jugadores están en sala, cuando ambos registran su secreto válido, entonces inicia la partida.

## HU-03: Juego por turnos en PvP
Como jugador en sala, quiero turnarme con mi rival para adivinar su número.

### Criterios de aceptación
- Dado que la partida está en curso, cuando no es mi turno e intento jugar, entonces el servicio responde error de turno.
- Dado que es mi turno y envío un intento válido, cuando se evalúa, entonces el turno pasa al otro jugador si no hay 4 fijas.
- Dado que un jugador logra 4 fijas, cuando el servidor actualiza la partida, entonces marca ganador y finaliza el juego.

## HU-04: Rejugar o salir
Como jugador, quiero poder volver a jugar en la misma sala o salir al menú principal.

### Criterios de aceptación
- Dado que una partida en sala terminó, cuando se pulsa "Volver a jugar en esta sala", entonces la sala reinicia secretos e historial de intentos.
- Dado que estoy en una partida, cuando pulso "Salir al menú", entonces regreso a la vista principal.

## HU-05: Persistencia de partidas
Como administrador, quiero que el servidor almacene partidas y jugadas para trazabilidad.

### Criterios de aceptación
- Dado que se crea una partida, cuando se persiste en BD, entonces queda registrado modo, jugadores y estado.
- Dado que se realiza un intento, cuando se evalúa, entonces se almacena en la tabla de jugadas con picas/fijas.
- Dado que termina una partida, cuando hay ganador, entonces queda registrado en la tabla de partidas.
