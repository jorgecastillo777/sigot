import Logo from "../../components/Logo";

export default function ContenedorAuth({ titulo, subtitulo, children, ancho = "max-w-md" }) {
  return (
    <div className="flex min-h-[calc(100vh-4rem)] items-center justify-center bg-gradient-to-br from-teal-50 via-white to-orange-50 px-4 py-12">
      <div className={`w-full ${ancho} rounded-3xl bg-white p-6 shadow-xl ring-1 ring-slate-200 sm:p-8`}>
        <div className="mb-6 flex flex-col items-center text-center">
          <Logo />
          <h1 className="mt-4 text-2xl font-bold text-slate-800">{titulo}</h1>
          {subtitulo && <p className="mt-1 text-sm text-slate-500">{subtitulo}</p>}
        </div>
        {children}
      </div>
    </div>
  );
}
