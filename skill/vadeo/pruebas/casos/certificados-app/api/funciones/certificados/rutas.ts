export const rutas = app.post("/", crear).post("/:id/anular", anular).post("/lote", cargarLote).get("/", listar);
