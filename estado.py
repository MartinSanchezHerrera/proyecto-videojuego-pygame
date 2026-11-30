from settings import VIDAS_INICIALES, MUNICION_INICIAL


class Estado:
    """Estadisticas globales de la partida."""

    def __init__(self):
        self.nuevo_juego()

    def nuevo_juego(self):
        self.vidas = VIDAS_INICIALES
        self.muertes = 0
        self.puntaje = 0
        self.tiempo = 0.0
        self.nivel = 1
        self.eliminados = 0
        self.enemigos_total = 0
        self.enemigos_restantes = 0
        self.municion = MUNICION_INICIAL
        self.llaves = 0

    def reiniciar_nivel(self, tras_muerte):
        """Al morir se pierden llaves y municion; al avanzar solo las llaves."""
        self.llaves = 0
        if tras_muerte:
            self.municion = MUNICION_INICIAL
        else:
            self.municion = max(self.municion, MUNICION_INICIAL)

    def tiempo_texto(self):
        s = int(self.tiempo)
        return f"{s // 60:02d}:{s % 60:02d}"
