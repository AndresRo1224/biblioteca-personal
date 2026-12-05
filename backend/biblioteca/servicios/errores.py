class ErrorNegocio(Exception):
    def __init__(self, estado, detalle):
        super().__init__(str(detalle))
        self.estado = estado
        self.detalle = detalle
