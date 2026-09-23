from datetime import datetime, date
from sqlalchemy import text
from extensions import db
from models.evento import Evento

class EventosService:
    @staticmethod
    def get_all_eventos():
        return Evento.query.order_by(Evento.fecha_evento.asc(), Evento.hora_inicio.asc()).all()

    @staticmethod
    def get_evento_by_id(id_evento):
        return Evento.query.get(id_evento)

    @staticmethod
    def _verificar_disponibilidad(id_cancha, fecha, hora_inicio, hora_fin, id_evento_excluir=None):
        """
        Verifica que la cancha se encuentre libre durante todo el intervalo solicitado (RF5 & RF6).
        - Consulta eventos existentes no cancelados en la misma cancha y fecha.
        - Consulta reservas activas (solo lectura) en la misma cancha y fecha.
        """
        # 1. Comprobar contra otros eventos en la misma cancha y fecha (no cancelados)
        query_evento = Evento.query.filter(
            Evento.id_cancha == id_cancha,
            Evento.fecha_evento == fecha,
            Evento.estado_evento != "Cancelado",
            Evento.hora_inicio < hora_fin,
            Evento.hora_fin > hora_inicio
        )
        if id_evento_excluir:
            query_evento = query_evento.filter(Evento.id_evento != id_evento_excluir)

        evento_solapado = query_evento.first()
        if evento_solapado:
            h_ini = evento_solapado.hora_inicio.strftime("%H:%M")
            h_fin = evento_solapado.hora_fin.strftime("%H:%M")
            raise ValueError(
                f"Conflicto de ocupación: La cancha ya tiene asignado el evento '{evento_solapado.nombre_evento}' ({h_ini} - {h_fin})."
            )

        # 2. Consulta de solo lectura sobre la tabla reserva (RF6)
        reserva_choque = db.session.execute(
            text("""
                SELECT id_reserva, hora_inicio, hora_fin 
                FROM reserva 
                WHERE id_cancha = :cancha 
                  AND fecha_reserva = :fecha 
                  AND estado_reserva <> 'cancelada'
                  AND (hora_inicio < :fin AND hora_fin > :inicio)
                LIMIT 1
            """),
            {
                "cancha": id_cancha,
                "fecha": fecha,
                "inicio": hora_inicio,
                "fin": hora_fin
            }
        ).fetchone()

        if reserva_choque:
            r_ini = str(reserva_choque[1])[:5]
            r_fin = str(reserva_choque[2])[:5]
            raise ValueError(
                f"Conflicto de ocupación: La cancha cuenta con una reserva activa en ese horario ({r_ini} - {r_fin})."
            )

    @staticmethod
    def create_evento(data):
        fecha = datetime.strptime(data["fecha_evento"], "%Y-%m-%d").date()
        if fecha < date.today():
            raise ValueError("La fecha del evento no puede ser anterior a la fecha actual.")

        inicio = datetime.strptime(data["hora_inicio"], "%H:%M").time()
        fin = datetime.strptime(data["hora_fin"], "%H:%M").time()

        if fin <= inicio:
            raise ValueError("La hora de fin debe ser posterior a la hora de inicio.")

        id_cancha = int(data["id_cancha"])

        # Verificar disponibilidad de la cancha (RF5 & RF6)
        EventosService._verificar_disponibilidad(id_cancha, fecha, inicio, fin)

        nuevo_evento = Evento(
            nombre_evento=data["nombre_evento"],
            tipo_evento=data.get("tipo_evento"),
            fecha_evento=fecha,
            hora_inicio=inicio,
            hora_fin=fin,
            cupo_maximo=data.get("cupo_maximo"),
            organizador=data.get("organizador"),
            descripcion=data.get("descripcion"),
            id_cancha=id_cancha,
            estado_evento="Programado"
        )

        db.session.add(nuevo_evento)
        db.session.commit()
        return nuevo_evento

    @staticmethod
    def update_evento(id_evento, data):
        evento = Evento.query.get(id_evento)
        if not evento:
            return None

        nueva_fecha = evento.fecha_evento
        nuevo_inicio = evento.hora_inicio
        nuevo_fin = evento.hora_fin
        nueva_cancha = evento.id_cancha
        tiempo_o_cancha_cambio = False

        if "fecha_evento" in data and data["fecha_evento"]:
            f = datetime.strptime(data["fecha_evento"], "%Y-%m-%d").date()
            if f < date.today():
                raise ValueError("La fecha del evento no puede ser anterior a la fecha actual.")
            if f != evento.fecha_evento:
                nueva_fecha = f
                tiempo_o_cancha_cambio = True

        if "hora_inicio" in data and data["hora_inicio"]:
            hi = datetime.strptime(data["hora_inicio"], "%H:%M").time()
            if hi != evento.hora_inicio:
                nuevo_inicio = hi
                tiempo_o_cancha_cambio = True

        if "hora_fin" in data and data["hora_fin"]:
            hf = datetime.strptime(data["hora_fin"], "%H:%M").time()
            if hf != evento.hora_fin:
                nuevo_fin = hf
                tiempo_o_cancha_cambio = True

        if "id_cancha" in data and data["id_cancha"]:
            c = int(data["id_cancha"])
            if c != evento.id_cancha:
                nueva_cancha = c
                tiempo_o_cancha_cambio = True

        if nuevo_fin <= nuevo_inicio:
            raise ValueError("La hora de fin debe ser posterior a la hora de inicio.")

        # Revalidar disponibilidad si cambiaron cancha, fecha u horario (RF7)
        if tiempo_o_cancha_cambio and evento.estado_evento != "Cancelado":
            EventosService._verificar_disponibilidad(
                nueva_cancha, nueva_fecha, nuevo_inicio, nuevo_fin, id_evento_excluir=id_evento
            )

        # Aplicar actualizaciones
        if "nombre_evento" in data:
            evento.nombre_evento = data["nombre_evento"]
        if "tipo_evento" in data:
            evento.tipo_evento = data["tipo_evento"]
        evento.fecha_evento = nueva_fecha
        evento.hora_inicio = nuevo_inicio
        evento.hora_fin = nuevo_fin
        evento.id_cancha = nueva_cancha
        if "cupo_maximo" in data:
            evento.cupo_maximo = data["cupo_maximo"]
        if "organizador" in data:
            evento.organizador = data["organizador"]
        if "descripcion" in data:
            evento.descripcion = data["descripcion"]

        db.session.commit()
        return evento

    @staticmethod
    def cancelar_evento(id_evento):
        """
        Cancela lógicamente un evento asignando estado_evento='Cancelado' (RF8).
        Preserva el registro para historial y libera la ocupación de la cancha.
        """
        evento = Evento.query.get(id_evento)
        if not evento:
            return None
        evento.estado_evento = "Cancelado"
        db.session.commit()
        return evento

    @staticmethod
    def delete_evento(id_evento):
        """
        Elimina físicamente un evento erróneo de la base de datos (RF9).
        Exclusivo para el Administrador.
        """
        evento = Evento.query.get(id_evento)
        if not evento:
            return False
        db.session.delete(evento)
        db.session.commit()
        return True
