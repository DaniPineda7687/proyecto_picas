Feature: Servicio de Picas y Fijas

  Scenario: Ganar una partida solo
    Given existe una partida solo para "Ana" con secreto de máquina "1234"
    When "Ana" intenta con "1234" en esa partida solo
    Then la partida solo queda terminada y gana "Ana"

  Scenario: Limitar una sala a dos jugadores
    Given existe una sala creada por "Ana"
    When se unen "Beto" y luego "Carla" a esa sala
    Then la sala acepta a "Beto" y rechaza a "Carla"

  Scenario: Turnos en partida de sala
    Given existe una sala lista para jugar entre "Ana" y "Beto"
    When "Beto" intenta adivinar primero en esa sala
    Then el servicio rechaza porque no es su turno
