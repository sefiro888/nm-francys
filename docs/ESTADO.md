# NM Francy's · propuesta de web (demo) — estado 02/12/2026

Web estática multipágina generada con Python. **No editar los HTML a mano**:

    python -X utf8 tools/preparar_imagenes.py   # fotos reales → assets/img (webp), logotipo transparente, favicon
    python -X utf8 tools/build.py               # 15 páginas en español + gl/ y pt/ (llama solo a tools/i18n.py)
    python -m http.server 8112                  # vista local (.claude/launch.json)

## Qué incluye
- 15 páginas: inicio, carta completa con buscador y filtros, 7 especialidades (alisados, color, cortes, uñas, cejas y pestañas, facial y depilación, masajes), el salón y equipo, galería filtrable con visor, opiniones filtrables, reservar (agenda incrustada), contacto, aviso legal.
- **Booksy integrado por servicio** (como Lumá Concept): cada botón abre el widget oficial `booksy.com/widget-2021` (id 164796) en una ventana dentro de la web con `variantId` del servicio/variante exacta (53 opciones). Probado: «Alisado brasileño · Pelo medio» abre la agenda en ese servicio a 70 €.
- Calculadora de alisado (técnica × largo → precio, duración y reserva directa), combo «Mirada Perfecta», equipo, «Nuestro espacio», Instagram con sus 7 destacados, FAQ con datos estructurados, mapa, estado abierto/cerrado, botones flotantes de WhatsApp e Instagram, barra de reserva en móvil.

## Datos (ver FUENTES.md)
- Titular: Ana Francisca dos Santos (aviso legal de su web). Calle San Luis 44 bajo, 15007 A Coruña (Los Mallos, cerca de Cafetería Ander).
- Teléfonos: 660 854 871 (principal y WhatsApp de la bio de Instagram) y 646 522 000 (WhatsApp de su web y de promociones).
- Email: nmfrancys2025@gmail.com (Páxinas Galegas). Su web muestra info@salondebellezanmfracys.com (con errata en el dominio): no se usa.
- Equipo: Francys (fundadora), Nina (reseñas Google y Booksy), María (masajes, reseñas Google), Thaís Teixeira (Booksy, @bdbrowsthais).

## Pendiente / a validar con la clienta
- **Horario**: se usa el de Páxinas Galegas (L–V 10–20, S 10–17, D 12–17). Booksy (agenda de Thaís) dice M–V 10–19 y S 11–18. Confirmar.
- **Fotos y vídeos de Instagram**: se leyeron las 68 publicaciones y 7 destacados (textos, fechas, promociones), pero no se descargaron los archivos (pendiente de permiso para descargar). Con ellos se pueden añadir reels y un visor de historias como en Lumá.
- Precios de servicios sin Booksy (masajes, botox, extensiones, gel/acrílico…) → «Consultar» por WhatsApp. Pedir carta de precios.
- Fotos del equipo (Francys, Nina, María): ahora se usan fotos de sus trabajos.
- Aviso legal orientativo.

## Versión 2 «viva» (02/12/2026)
- Capa nueva `assets/css/nm-vivo.css` (después de `nm.css`) y bloque «vida» al final de `assets/js/nm.js`: barra de progreso, parallax de marcas de agua y relieve 3D al pasar el ratón.
- 18 marcas de agua en `assets/deco/`, todas acuarelas de la demo de Lumá Concept con guiños a Brasil (bandera, colibrí con bandera, ipê amarelo, flor de maracuyá, monstera, helecho, laurel). Se quitaron (03/12/2026) las de línea rosa de Jennifer Otayza y las de Salón By Kristel; el sol de Lumá no se usa por ser su marca. `decorar()` en `tools/build.py` pone una en cada sección según la página (`DECO`).
- Header nuevo: cinta animada en la barra superior, sello giratorio en el monograma, subrayado degradado, iconos de WhatsApp y teléfono, mega menú con panel «Lo más reservado» y menú móvil con miniaturas.
- Cabeceras de todas las páginas: fondo con manchas de color animadas, palabra gigante en contorno, mariposas (del logo), destellos, collage con efecto Ken Burns, sello de valoración, chip de precio real y onda inferior.
- Se ha quitado «Falamos português» de la barra superior y del hero. La dueña es brasileña; solo queda en la FAQ «¿Habláis portugués?».

## Versión 3 (03/12/2026) — `assets/css/nm-plus.css`
- **Paso a paso interactivo**: la línea se va llenando con un brillo del 1 al 5, el paso activo crece, brilla y tiene un anillo que se completa. Avanza solo en bucle; al pasar el ratón o tocar un paso se queda en él. En móvil es una línea vertical.
- **Carta de servicios** (servicios y cada especialidad): fichas más separadas, tipografías Fraunces (nombres y precios) y Manrope (textos) desde Google Fonts, icono por especialidad, etiquetas de duración, reserva online, WhatsApp o promoción, y animación al aparecer y al pasar el ratón.
- **Cabecera**: WhatsApp verde con onda, teléfono dorado que «suena», y «Reservar cita» con degradado en movimiento y destello.
- **Barra fija en móvil** siempre visible: WhatsApp, Instagram, Reservar (Booksy, botón central), Cómo llegar y Llamar. Sustituye a los botones flotantes en móvil.

## Versión 4 (03/12/2026) — idiomas y fluidez
- **Tres idiomas**: español (raíz), gallego (`gl/`) y portugués de Brasil (`pt/`), 45 páginas. Selector con banderas (España, Galicia y Brasil) en la cabecera y en el menú del móvil; cada idioma enlaza a la misma página en los otros.
- `tools/i18n.py`: extrae los textos de las páginas ya generadas a `data/i18n/fuente.tsv` (número · texto) y aplica `data/i18n/gl-*.tsv` y `pt-*.tsv`. Si un texto nuevo no tiene traducción, sale en español y se lista en `data/i18n/_faltan-gl.json` / `_faltan-pt.json`: añadir su número y traducción a un `.tsv`.
- No se traducen las citas de las reseñas (textos reales). Los mensajes de WhatsApp, los textos del JS (abierto/cerrado, ventana de reserva) y los datos estructurados sí. Booksy se abre en portugués en `pt/` (en gallego no existe; sale en español).
- **Fluidez**: sin desenfoque animado en las manchas, marcas de agua sin modo de fusión, parallax sin recálculos forzados (y desactivado en móvil), animaciones en pausa fuera de pantalla, menos cristal esmerilado en móvil.
- Marcas de agua algo más visibles (escritorio .24, móvil .26). Comprobado: 15 páginas × 3 idiomas × escritorio y móvil sin desbordes ni enlaces rotos.
- **Revisar con la clienta**: las traducciones (gallego y portugués) las hizo Claude; conviene que las lea alguien nativo.

## Compartir por WhatsApp (04/12/2026)
- Imagen para compartir nueva `assets/img/og.jpg` (1200×630: logo centrado, servicios, dirección y 4,8 ★), generada con `tools/og_imagen.py` (también la llama `preparar_imagenes.py`).
- Metadatos Open Graph y Twitter con **URLs absolutas** (`SITE` en `tools/build.py`, ahora `https://sefiro888.github.io/nm-francys/`): og:url por página e idioma, og:image con tamaño y texto alternativo, og:site_name. Si cambia la dirección pública, cambiar `SITE` y regenerar. Al cambiar la imagen, subir `OG_V`.
- Mensaje para enviar a la clienta: `docs/mensaje-whatsapp.txt`.

## Cabeceras alternativas y sin mariposas (04/12/2026)
- `butterflies()` en `tools/build.py` ya no devuelve nada: no hay mariposas voladoras en ninguna página ni idioma (quedan las diminutas del carrusel superior y el logo).
- 3 opciones de cabecera del inicio para comparar: `header-1.html` (pantalla completa con fotos que se funden), `header-2.html` (centrada con arcos de fotos a cada especialidad), `header-3.html` (mitad oscura + columnas de fotos en movimiento). Estilos en `assets/css/nm-hero.css`; se generan en `index()` con `hero_opcion(n)`. No se traducen ni indexan (`i18n.paginas()` las salta). Al elegir una: pasar su HTML al `<section class="hero">` de `index()`, mover el CSS a `nm-plus.css` y borrar el resto.
- Segunda tanda de cabeceras (04/12/2026): `header-4.html` (revista: titular con la foto dentro de las letras + índice numerado de especialidades), `header-5.html` (interactiva: lista de servicios que cambia la foto grande) y `header-6.html` (bento: mosaico de tarjetas con valoración, precio, dirección y estado abierto/cerrado). Mismo mecanismo que 1-3 (`hero_opcion(n)`, `nm-hero.css`).
- Cabecera con vídeo (04/12/2026): `header-7.html`. El vídeo (`assets/video/hero.mp4` 1080p y `hero-720.mp4` para móvil, póster `assets/img/hero-poster.jpg`) se genera con `python -X utf8 tools/hacer_video.py` a partir de las fotos reales: tres columnas que cambian de foto con fundidos y zoom lento, bucle de 20 s. No hay vídeos reales del salón descargados; si se quiere usar sus reels de Instagram hace falta permiso para descargarlos.

## Portada definitiva del inicio (04/12/2026)
- **Por defecto** (`index.html`, `gl/`, `pt/`): opción 3 — mitad oscura con el texto y columnas de fotos en movimiento. **Alternativas** (no se traducen ni se indexan, llevan una barrita para cambiar): `header-2.html` (centrada con arcos de fotos a cada especialidad) y `header-7.html` (vídeo de fondo). Se quitaron las demás opciones; las mariposas voladoras también.
- Estilos en `assets/css/nm-hero.css` (solo se carga en estas páginas); HTML en `hero_opcion(3|7)` de `tools/build.py`. Textos nuevos traducidos en `data/i18n/gl-3.tsv` y `pt-3.tsv` (836, 837).
- Vídeo: `python -X utf8 tools/hacer_video.py` genera `assets/video/hero.mp4` (1080p, 3 columnas) y `hero-movil.mp4` (720×1280 vertical, una foto a pantalla completa) + pósters. Si se prefiere dejar la 7 como portada, cambiar `hero_opcion(3)` por `hero_opcion(7)` en `index()`.
- Revisión móvil: las 45 páginas a 320, 375 y 414 px sin desbordes ni imágenes rotas, y la portada además a 360 px.
- **Decisión (04/12/2026)**: se mantienen las 3 portadas (3 por defecto, 2 arcos, 7 vídeo) para que la clienta elija. Las tres llevan abajo un selector «Elige 3 · 2 · 7» (solo en español; gl/ y pt/ no lo llevan). Cuando elija: dejar su `hero_opcion(n)` en `index()`, borrar `barra_opciones`, `header-2/7.html` y, si no es la 7, `assets/video/` y los pósters `hero-poster*.jpg`.
