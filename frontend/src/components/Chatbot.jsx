import { Bot, Loader2, MessageCircle, Send, X } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { Link } from "react-router";

import api, { mensajeError } from "../api/cliente";
import { dinero } from "../utils/formato";

const sesion = (() => {
  let valor = sessionStorage.getItem("sigot_chat");
  if (!valor) {
    valor = crypto.randomUUID?.() || String(Date.now());
    sessionStorage.setItem("sigot_chat", valor);
  }
  return valor;
})();

function Mensaje({ mensaje, onCerrar }) {
  if (mensaje.autor === "usuario")
    return <div className="ml-auto max-w-[85%] rounded-2xl rounded-br-sm bg-teal-700 px-3 py-2 text-sm text-white">{mensaje.texto}</div>;
  return (
    <div className="max-w-[92%] space-y-2">
      <div className={`whitespace-pre-line rounded-2xl rounded-bl-sm px-3 py-2 text-sm ${mensaje.error ? "bg-red-50 text-red-700" : "bg-slate-100 text-slate-800"}`}>{mensaje.texto}</div>
      {mensaje.tarjetas?.map((t) => (
        <Link key={`${t.tipo}-${t.id}`} to={t.ruta} onClick={onCerrar} className="flex gap-2 rounded-xl bg-white p-2 ring-1 ring-slate-200 hover:ring-teal-500">
          {t.imagen && <img src={t.imagen} alt="" className="size-14 shrink-0 rounded-lg object-cover" />}
          <div className="min-w-0">
            <p className="truncate text-sm font-semibold text-slate-800">{t.titulo}</p>
            <p className="truncate text-xs text-slate-500">{t.subtitulo}</p>
            {t.precio_final && <p className="text-xs font-bold text-teal-700">Desde {dinero(t.precio_final)}</p>}
          </div>
        </Link>
      ))}
      {mensaje.whatsapp && (
        <a href={mensaje.whatsapp} target="_blank" rel="noreferrer" className="inline-flex items-center gap-2 rounded-full bg-emerald-500 px-3 py-1.5 text-sm font-semibold text-white hover:bg-emerald-600">
          <MessageCircle className="size-4" /> Escribir por WhatsApp
        </a>
      )}
    </div>
  );
}

export default function Chatbot() {
  const [abierto, setAbierto] = useState(false);
  const [mensajes, setMensajes] = useState([]);
  const [sugerencias, setSugerencias] = useState([]);
  const [texto, setTexto] = useState("");
  const [enviando, setEnviando] = useState(false);
  const final = useRef(null);

  useEffect(() => {
    final.current?.scrollIntoView({ behavior: "smooth" });
  }, [mensajes, enviando]);

  const agregarRespuesta = (data) => {
    setMensajes((m) => [...m, { autor: "bot", texto: data.respuesta, tarjetas: data.tarjetas, whatsapp: data.whatsapp_url }]);
    setSugerencias(data.sugerencias || []);
  };

  const abrir = async () => {
    setAbierto(true);
    if (mensajes.length) return;
    setEnviando(true);
    try {
      agregarRespuesta((await api.get("/chatbot/mensaje/")).data);
    } catch (error) {
      setMensajes([{ autor: "bot", texto: mensajeError(error), error: true }]);
    } finally {
      setEnviando(false);
    }
  };

  const enviar = async (contenido) => {
    const limpio = contenido.trim().slice(0, 500);
    if (!limpio || enviando) return;
    setMensajes((m) => [...m, { autor: "usuario", texto: limpio }]);
    setTexto("");
    setSugerencias([]);
    setEnviando(true);
    try {
      agregarRespuesta((await api.post("/chatbot/mensaje/", { mensaje: limpio, sesion })).data);
    } catch (error) {
      setMensajes((m) => [...m, { autor: "bot", texto: error.response?.status === 429 ? "Estás enviando mensajes muy rápido. Espera un momento." : mensajeError(error), error: true }]);
    } finally {
      setEnviando(false);
    }
  };

  return (
    <>
      {!abierto && (
        <button onClick={abrir} className="fixed bottom-5 right-5 z-40 print:hidden flex items-center gap-2 rounded-full bg-teal-700 px-4 py-3 font-semibold text-white shadow-lg transition hover:bg-teal-800" aria-label="Abrir asistente virtual">
          <Bot className="size-5" /> <span className="hidden sm:inline">¿Te ayudo?</span>
        </button>
      )}
      {abierto && (
        <section className="fixed inset-x-2 bottom-2 z-50 flex h-[75vh] flex-col overflow-hidden rounded-2xl bg-white shadow-2xl ring-1 ring-slate-200 sm:inset-x-auto sm:right-5 sm:bottom-5 sm:h-[560px] sm:w-96" aria-label="Asistente virtual">
          <header className="flex items-center gap-3 bg-teal-700 px-4 py-3 text-white">
            <span className="flex size-9 items-center justify-center rounded-full bg-white/20"><Bot className="size-5" /></span>
            <div className="flex-1">
              <p className="font-semibold">Asistente SIGOT</p>
              <p className="text-xs text-white/80">Destinos, paquetes, precios y ofertas</p>
            </div>
            <button onClick={() => setAbierto(false)} className="rounded-lg p-1 hover:bg-white/20" aria-label="Cerrar asistente"><X className="size-5" /></button>
          </header>
          <div className="flex-1 space-y-3 overflow-y-auto p-4" aria-live="polite">
            {mensajes.map((m, i) => <Mensaje key={i} mensaje={m} onCerrar={() => setAbierto(false)} />)}
            {enviando && <Loader2 className="size-5 animate-spin text-teal-700" />}
            <div ref={final} />
          </div>
          {sugerencias.length > 0 && (
            <div className="flex gap-2 overflow-x-auto border-t border-slate-100 px-3 py-2">
              {sugerencias.map((s) => (
                <button key={s} onClick={() => enviar(s)} className="shrink-0 rounded-full bg-teal-50 px-3 py-1 text-xs font-medium text-teal-800 hover:bg-teal-100">{s}</button>
              ))}
            </div>
          )}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              enviar(texto);
            }}
            className="flex gap-2 border-t border-slate-200 p-3"
          >
            <input value={texto} onChange={(e) => setTexto(e.target.value)} maxLength={500} placeholder="Escribe tu pregunta..." aria-label="Mensaje" className="flex-1 rounded-full border border-slate-300 px-4 py-2 text-sm outline-none focus:border-teal-600" />
            <button disabled={!texto.trim() || enviando} className="flex size-10 items-center justify-center rounded-full bg-teal-700 text-white disabled:opacity-50" aria-label="Enviar"><Send className="size-4" /></button>
          </form>
        </section>
      )}
    </>
  );
}
