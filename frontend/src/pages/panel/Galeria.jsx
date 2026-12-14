import { Star, Trash2, Upload } from "lucide-react";
import { useState } from "react";

import api, { erroresDeCampos, mensajeError } from "../../api/cliente";
import { Alerta, Boton, Campo, Casilla, EstadoCarga } from "../../components/ui";
import { useApi } from "../../hooks/useApi";

const TIPOS = ["image/jpeg", "image/png", "image/webp"];

/** Galería de imágenes de un destino o paquete: subir archivo (Cloudinary) o enlazar una URL. */
export default function Galeria({ endpoint }) {
  const { datos, cargando, error, recargar } = useApi(endpoint);
  const [archivo, setArchivo] = useState(null);
  const [url, setUrl] = useState("");
  const [principal, setPrincipal] = useState(false);
  const [estado, setEstado] = useState({ enviando: false, mensaje: null });

  const subir = async (e) => {
    e.preventDefault();
    if (!archivo && !url) return setEstado({ mensaje: { tipo: "error", texto: "Seleccione un archivo o escriba una URL." } });
    if (archivo && !TIPOS.includes(archivo.type)) return setEstado({ mensaje: { tipo: "error", texto: "Solo se permiten imágenes JPG, PNG o WEBP." } });
    if (archivo && archivo.size > 5 * 1024 * 1024) return setEstado({ mensaje: { tipo: "error", texto: "La imagen no puede superar 5 MB." } });
    const formulario = new FormData();
    if (archivo) formulario.append("imagen", archivo);
    if (url) formulario.append("url_externa", url);
    formulario.append("es_principal", principal);
    setEstado({ enviando: true, mensaje: null });
    try {
      await api.post(`${endpoint}imagenes/`, formulario);
      setArchivo(null);
      setUrl("");
      e.target.reset();
      setEstado({ enviando: false, mensaje: { tipo: "exito", texto: "Imagen agregada." } });
      recargar();
    } catch (err) {
      const campos = erroresDeCampos(err);
      setEstado({ enviando: false, mensaje: { tipo: "error", texto: campos.imagen || campos.url_externa || mensajeError(err) } });
    }
  };

  const eliminar = async (imagen) => {
    if (!window.confirm("¿Eliminar esta imagen?")) return;
    try {
      await api.delete(`${endpoint}imagenes/${imagen.id}/`);
      recargar();
    } catch (err) {
      setEstado({ mensaje: { tipo: "error", texto: mensajeError(err) } });
    }
  };

  return (
    <div className="space-y-4">
      <EstadoCarga cargando={cargando && !datos} error={error}>
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
          {(datos?.imagenes || []).map((imagen) => (
            <div key={imagen.id} className="group relative overflow-hidden rounded-xl ring-1 ring-slate-200">
              <img src={imagen.url} alt={imagen.descripcion || "Imagen"} className="h-28 w-full object-cover" />
              {imagen.es_principal && (
                <span className="absolute left-2 top-2 inline-flex items-center gap-1 rounded-full bg-orange-500 px-2 py-0.5 text-xs font-semibold text-white">
                  <Star className="size-3" /> Principal
                </span>
              )}
              <button onClick={() => eliminar(imagen)} className="absolute right-2 top-2 rounded-full bg-white/90 p-1.5 text-red-600 shadow" aria-label="Eliminar imagen">
                <Trash2 className="size-4" />
              </button>
            </div>
          ))}
          {datos?.imagenes?.length === 0 && <p className="col-span-full text-sm text-slate-500">Aún no hay imágenes.</p>}
        </div>
      </EstadoCarga>
      <form onSubmit={subir} className="space-y-3 rounded-xl bg-slate-50 p-4">
        <p className="text-sm font-semibold text-slate-700">Agregar imagen</p>
        <Campo type="file" name="imagen" accept={TIPOS.join(",")} etiqueta="Archivo (JPG, PNG o WEBP, máx. 5 MB)" onChange={(e) => setArchivo(e.target.files[0] || null)} />
        <Campo type="url" name="url_externa" etiqueta="o URL de una imagen" placeholder="https://..." value={url} onChange={(e) => setUrl(e.target.value)} />
        <Casilla etiqueta="Usar como imagen principal" checked={principal} onChange={(e) => setPrincipal(e.target.checked)} />
        {estado.mensaje && <Alerta tipo={estado.mensaje.tipo}>{estado.mensaje.texto}</Alerta>}
        <Boton type="submit" cargando={estado.enviando}>
          <Upload className="size-4" /> Subir
        </Boton>
      </form>
    </div>
  );
}
