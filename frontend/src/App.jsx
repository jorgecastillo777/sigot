import { lazy, Suspense, useEffect } from "react";
import { Route, Routes, useLocation } from "react-router";

import Chatbot from "./components/Chatbot";
import RutaProtegida from "./components/RutaProtegida";
import { Cargando } from "./components/ui";
import LayoutPublico from "./layouts/LayoutPublico";
import Login from "./pages/auth/Login";
import RecuperarPassword from "./pages/auth/RecuperarPassword";
import Registro from "./pages/auth/Registro";
import RestablecerPassword from "./pages/auth/RestablecerPassword";
import DestinoDetalle from "./pages/DestinoDetalle";
import Destinos from "./pages/Destinos";
import Inicio from "./pages/Inicio";
import NoEncontrado from "./pages/NoEncontrado";
import Ofertas from "./pages/Ofertas";
import PagoResultado from "./pages/PagoResultado";
import PaqueteDetalle from "./pages/PaqueteDetalle";
import Paquetes from "./pages/Paquetes";
import Reservar from "./pages/Reservar";
import Portafolio from "./pages/turismo/Portafolio";
import RecorridoDetalle from "./pages/turismo/RecorridoDetalle";

// El panel se carga por partes para que el sitio público abra más rápido
const LayoutPanel = lazy(() => import("./layouts/LayoutPanel"));
const Resumen = lazy(() => import("./pages/panel/Resumen"));
const Reservas = lazy(() => import("./pages/panel/Reservas"));
const ReservaDetalle = lazy(() => import("./pages/panel/ReservaDetalle"));
const NuevaReserva = lazy(() => import("./pages/panel/NuevaReserva"));
const ConvertirCotizacion = lazy(() => import("./pages/panel/ConvertirCotizacion"));
const Capacitaciones = lazy(() => import("./pages/panel/Capacitaciones"));
const Asistencia = lazy(() => import("./pages/panel/Asistencia"));
const Reportes = lazy(() => import("./pages/panel/Reportes"));
const Gestion = lazy(() => import("./pages/panel/Gestion"));
const EditorItinerario = lazy(() => import("./pages/panel/EditorItinerario"));
const Perfil = lazy(() => import("./pages/panel/Perfil"));
const Roles = lazy(() => import("./pages/panel/Roles"));
const TurismoInicio = lazy(() => import("./pages/panel/turismo/TurismoInicio"));
const FichaRecorrido = lazy(() => import("./pages/panel/turismo/FichaRecorrido"));
const FichaPrestador = lazy(() => import("./pages/panel/turismo/FichaPrestador"));
const ValidarDiligenciamiento = lazy(() => import("./pages/panel/turismo/ValidarDiligenciamiento"));
const FormulariosInicio = lazy(() => import("./pages/panel/turismo/formularios/FormulariosInicio"));
const FormularioPortafolio = lazy(() => import("./pages/panel/turismo/formularios/FormularioPortafolio"));
const FormularioFichaTecnica = lazy(() => import("./pages/panel/turismo/formularios/FormularioFichaTecnica"));
const TURISMO = ["turismo.gestionar", "turismo.catalogos"];

function SubirAlNavegar() {
  const { pathname } = useLocation();
  useEffect(() => {
    window.scrollTo(0, 0); // en navegadores recientes devuelve una promesa: no se retorna
  }, [pathname]);
  return null;
}

export default function App() {
  return (
    <>
      <SubirAlNavegar />
      <Suspense fallback={<Cargando />}>
        <Routes>
          <Route element={<LayoutPublico />}>
            <Route index element={<Inicio />} />
            <Route path="destinos" element={<Destinos />} />
            <Route path="destinos/:id" element={<DestinoDetalle />} />
            <Route path="paquetes" element={<Paquetes />} />
            <Route path="paquetes/:id" element={<PaqueteDetalle />} />
            <Route path="ofertas" element={<Ofertas />} />
            <Route path="turismo" element={<Portafolio />} />
            <Route path="turismo/:id" element={<RecorridoDetalle />} />
            <Route path="login" element={<Login />} />
            <Route path="registro" element={<Registro />} />
            <Route path="recuperar-password" element={<RecuperarPassword />} />
            <Route path="restablecer-password" element={<RestablecerPassword />} />
            <Route element={<RutaProtegida />}>
              <Route path="reservar/:salidaId" element={<Reservar />} />
              <Route path="pagos/resultado" element={<PagoResultado />} />
            </Route>
            <Route path="*" element={<NoEncontrado />} />
          </Route>
          <Route
            path="panel"
            element={
              <RutaProtegida>
                <LayoutPanel />
              </RutaProtegida>
            }
          >
            <Route index element={<Resumen />} />
            <Route path="reservas" element={<Reservas />} />
            <Route path="reservas/nueva" element={<RutaProtegida permiso="reservas.gestionar"><NuevaReserva /></RutaProtegida>} />
            <Route path="reservas/:id" element={<ReservaDetalle />} />
            <Route path="cotizaciones/:id/convertir" element={<RutaProtegida permiso="cotizaciones.gestionar"><ConvertirCotizacion /></RutaProtegida>} />
            <Route path="capacitaciones" element={<Capacitaciones />} />
            <Route path="capacitaciones/:id" element={<RutaProtegida permiso="capacitaciones.gestionar"><Asistencia /></RutaProtegida>} />
            <Route path="reportes" element={<RutaProtegida permiso="reportes.ver"><Reportes /></RutaProtegida>} />
            <Route path="gestion/:recurso" element={<Gestion />} />
            <Route path="paquetes/:id/itinerario" element={<RutaProtegida permiso="itinerarios.gestionar"><EditorItinerario /></RutaProtegida>} />
            <Route path="roles" element={<RutaProtegida permiso="usuarios.gestionar"><Roles /></RutaProtegida>} />
            <Route path="turismo" element={<RutaProtegida permiso={TURISMO}><TurismoInicio /></RutaProtegida>} />
            <Route path="turismo/recorridos/:id" element={<RutaProtegida permiso="turismo.gestionar"><FichaRecorrido /></RutaProtegida>} />
            <Route path="turismo/prestadores/:id" element={<RutaProtegida permiso="turismo.gestionar"><FichaPrestador /></RutaProtegida>} />
            <Route path="turismo/formularios" element={<RutaProtegida permiso="turismo.gestionar"><FormulariosInicio /></RutaProtegida>} />
            <Route path="turismo/formularios/portafolio" element={<RutaProtegida permiso="turismo.gestionar"><FormularioPortafolio /></RutaProtegida>} />
            <Route path="turismo/formularios/ficha-tecnica" element={<RutaProtegida permiso="turismo.gestionar"><FormularioFichaTecnica /></RutaProtegida>} />
            <Route path="turismo/diligenciamientos/:id/validar" element={<RutaProtegida permiso="turismo.gestionar"><ValidarDiligenciamiento /></RutaProtegida>} />
            <Route path="perfil" element={<Perfil />} />
            <Route path="*" element={<NoEncontrado />} />
          </Route>
        </Routes>
      </Suspense>
      <Chatbot />
    </>
  );
}
