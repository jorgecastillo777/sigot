# Tareas del equipo hasta la entrega (Sprint 6 · 15–17 de diciembre de 2026)

Cada tarea se registra como **issue** en GitHub (plantilla *Tarea técnica*), se asigna a su responsable y se
mueve en el tablero **SIGOT - Scrum**. Todo cambio en el repositorio va en una **rama propia** con **pull request**,
y otro integrante lo revisa antes de fusionarlo.

Sitio: https://sigot-web.onrender.com · API: https://sigot-api-llw9.onrender.com/api/docs/

## `jorgecastillo777` · Product Owner y desarrollador líder
- [ ] Revisar y priorizar los issues que reporten Iván y NIkol; aceptar o rechazar cada corrección.
- [ ] Revisar y aprobar los pull requests del equipo.
- [ ] Proteger la rama `main` (PR obligatorio y checks del pipeline en verde).
- [ ] HU-00.7 (opcional): imágenes persistentes con Cloudinary.
- [ ] Publicar la Release `v1.0.0` el día de la entrega.
- [ ] Exposición: arquitectura, base de datos v2, Docker, CI/CD y despliegue (GitHub → GHCR → Render + Supabase).

## `montanovalentina-cyber` · Scrum Master
- [ ] HU-15.7: completar el tablero (gráfico *Burn up* en Insights, revisar columnas y campo Sprint).
- [ ] Dirigir la planeación del Sprint 6 y las dailies hasta la entrega.
- [ ] Llenar el acta del Sprint 6 (`docs/scrum/actas/SPRINT_6.md`) y el registro de reuniones con lo que realmente se trate.
- [ ] Dirigir la retrospectiva final.
- [ ] Exposición: Scrum (roles, sprints, tablero, ceremonias y métricas).

## `ivanandresruiz-ui` · Desarrollador / QA backend
- [ ] Probar la API en producción desde Swagger (`/api/docs/`) con los usuarios demo: autenticación, destinos, paquetes, reservas y turismo.
- [ ] Reportar cada fallo como issue (plantilla *Bug*) con pasos para reproducirlo.
- [ ] Corregir al menos un bug o mejora en su rama (`fix/...`) con pull request y el pipeline en verde.
- [ ] Ejecutar las pruebas en local con Docker (`docker compose up`) y documentar el resultado.
- [ ] Exposición: pruebas automáticas, linters y pipeline CI/CD.

## `valCodeX-404` · Desarrolladora / QA frontend
- [ ] Recorrer el sitio en producción con cada rol (visitante, cliente, operador y administrador) y los formularios de turismo.
- [ ] Reportar cada fallo como issue (plantilla *Bug*) con captura de pantalla.
- [ ] Revisar y actualizar `docs/MANUAL_USUARIO.md` en su rama con pull request.
- [ ] Corregir al menos un detalle de la interfaz en su rama (`fix/...`) con pull request.
- [ ] Exposición: demostración funcional del sitio.
