import { Compass } from "lucide-react";
import { Link } from "react-router";

export default function NoEncontrado() {
  return (
    <div className="mx-auto flex max-w-md flex-col items-center gap-3 px-4 py-24 text-center">
      <Compass className="size-14 text-teal-700" />
      <h1 className="text-3xl font-extrabold text-slate-800">Página no encontrada</h1>
      <p className="text-slate-500">Parece que esta ruta no existe o fue movida.</p>
      <Link to="/" className="rounded-lg bg-teal-700 px-5 py-2.5 font-medium text-white hover:bg-teal-800">
        Volver al inicio
      </Link>
    </div>
  );
}
