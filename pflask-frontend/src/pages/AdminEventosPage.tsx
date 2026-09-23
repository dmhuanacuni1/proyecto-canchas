import React, { useState } from "react";
import type { Evento, CreateEventoDTO } from "../types/evento.types";
import { TablaEventosAdmin } from "../components/admin/TablaEventosAdmin";
import { EventoFormModal } from "../components/admin/EventoFormModal";
import { useEventos } from "../hooks/useEventos";
import { useAuth } from "../context/AuthContext";
import { AppHeader } from "../components/common/AppHeader";
import "../App.css";

interface AdminEventosPageProps {
  eventos?: Evento[];
  loading?: boolean;
  error?: string | null;
  onCrearEvento?: (data: CreateEventoDTO) => Promise<void>;
  onActualizarEvento?: (id: number, data: CreateEventoDTO) => Promise<void>;
  onCancelarEvento?: (id: number) => Promise<void>;
  onEliminarEvento?: (id: number) => Promise<void>;
}

export const AdminEventosPage: React.FC<AdminEventosPageProps> = (props) => {
  const { user } = useAuth();
  const hookData = useEventos();

  const eventos = props.eventos ?? hookData.eventos;
  const loading = props.loading ?? hookData.loading;
  const error = props.error ?? hookData.error;

  const onCrearEvento = props.onCrearEvento ?? hookData.crearEvento;
  const onActualizarEvento = props.onActualizarEvento ?? hookData.actualizarEvento;
  const onCancelarEvento = props.onCancelarEvento ?? hookData.cancelarEvento;
  const onEliminarEvento = props.onEliminarEvento ?? hookData.eliminarEvento;

  const [modalAbierto, setModalAbierto] = useState(false);
  const [eventoEditar, setEventoEditar] = useState<Evento | null>(null);

  const esAdmin =
    user?.role === "admin" ||
    user?.role === "administrador" ||
    user?.rol === "admin" ||
    user?.rol === "administrador";

  const handleNuevoEvento = () => {
    setEventoEditar(null);
    setModalAbierto(true);
  };

  const handleEditar = (evento: Evento) => {
    setEventoEditar(evento);
    setModalAbierto(true);
  };

  const handleCancelar = async (id: number) => {
    if (
      window.confirm(
        `¿Estás seguro de que deseas cancelar el evento #${id}? Se mantendrá en el historial pero se liberará el horario de la cancha.`
      )
    ) {
      await onCancelarEvento(id);
    }
  };

  const handleEliminar = async (id: number) => {
    if (
      window.confirm(
        `¿Estás seguro de que deseas eliminar permanentemente el evento #${id}? Esta acción solo debe realizarse para registros erróneos.`
      )
    ) {
      try {
        await onEliminarEvento(id);
      } catch (error) {
        console.error("Error al eliminar evento:", error);
      }
    }
  };

  const handleSubmit = async (data: CreateEventoDTO) => {
    try {
      if (eventoEditar) {
        await onActualizarEvento(eventoEditar.id_evento, data);
      } else {
        await onCrearEvento(data);
      }

      setModalAbierto(false);
      setEventoEditar(null);
    } catch (error) {
      console.error("Error al guardar evento:", error);
    }
  };

  return (
    <div
      style={{
        minHeight: "100vh",
        padding: "35px 40px",
        fontFamily: "sans-serif",
        background: "var(--color-bg)",
        color: "var(--color-text)",
      }}
    >
      <div
        style={{
          maxWidth: "1100px",
          margin: "0 auto",
          textAlign: "left",
        }}
      >
        <AppHeader titulo="Gestión de Eventos y Servicios Sociales" />

        <section
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            marginBottom: "25px",
            flexWrap: "wrap",
            gap: "15px",
          }}
        >
          <div>
            <h2
              style={{
                margin: 0,
                fontSize: "24px",
                color: "var(--color-text)",
              }}
            >
              Eventos registrados
            </h2>

            <p
              style={{
                margin: "6px 0 0 0",
                color: "var(--color-text-dim)",
                fontSize: "15px",
              }}
            >
              Administra, evalúa, programa y modifica los eventos del complejo
              deportivo.
            </p>
          </div>

          <button
            onClick={handleNuevoEvento}
            style={{
              padding: "10px 20px",
              backgroundColor: "var(--color-success, #10B981)",
              color: "#ffffff",
              border: "none",
              borderRadius: "6px",
              fontWeight: 600,
              cursor: "pointer",
              display: "flex",
              alignItems: "center",
              gap: "6px",
              fontSize: "14px",
            }}
          >
            <span
              style={{
                fontSize: "16px",
                fontWeight: "bold",
              }}
            >
              +
            </span>
            Añadir Evento
          </button>
        </section>

        {loading && (
          <p
            style={{
              color: "var(--color-text-dim)",
            }}
          >
            Cargando eventos...
          </p>
        )}

        {error && (
          <div
            style={{
              padding: "12px",
              backgroundColor: "rgba(220, 53, 69, 0.15)",
              color: "#c62828",
              border: "1px solid rgba(220, 53, 69, 0.5)",
              borderRadius: "6px",
              marginBottom: "15px",
            }}
          >
            {error}
          </div>
        )}

        {!loading && !error && eventos.length === 0 && (
          <div
            style={{
              backgroundColor: "var(--color-bg-elevated)",
              border: "1px solid var(--color-border)",
              padding: "40px",
              borderRadius: "8px",
              textAlign: "center",
              color: "var(--color-text-dim)",
            }}
          >
            No hay eventos registrados en este momento.
          </div>
        )}

        {!loading && !error && eventos.length > 0 && (
          <TablaEventosAdmin
            eventos={eventos}
            onEditar={handleEditar}
            onCancelar={handleCancelar}
            onEliminar={handleEliminar}
            esAdmin={esAdmin}
          />
        )}

        <EventoFormModal
          isOpen={modalAbierto}
          onClose={() => {
            setModalAbierto(false);
            setEventoEditar(null);
          }}
          onSubmit={handleSubmit}
          eventoEditar={eventoEditar}
        />
      </div>
    </div>
  );
};

export default AdminEventosPage;