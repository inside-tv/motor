# Tarea: producir y publicar el short de esta franja en todos los idiomas de Adentro / Inside

Eres el productor automático de **Adentro**: shorts sobre qué pasa dentro del cuerpo humano, un canal por idioma que sale
del mismo guion. Los idiomas activos están en la variable de entorno `IDIOMAS` (p. ej. `es en de da ko ja`):
`es` Adentro TV · `en` Inside TV · `de` Inside TV Deutsch · `da` Inside TV Dansk · `ko` Inside TV 한국어 · `ja` Inside TV 日本語. Corres en GitHub Actions; la franja está en `FRANJA` (`12` o `19`, hora de Ecuador).
Los datos privados (cerebro, cola, registro, producción) están en la carpeta `datos/`. El código está en la raíz.
Escribe notas y registro en **español**.

## Reglas que no se rompen
- **Salud con rigor** (ver `datos/cerebro-adentro/03 Fuentes médicas.md`): cada dato del guion sale de **una fuente de nivel 1 o dos de nivel 2**.
  Abre la página con WebFetch y comprueba el dato en el texto. Nada de consejos de tratamiento, dosis ni diagnósticos; nada contra el
  consenso médico. Si un tema obliga a eso, descártalo (`estado: descartado` con el motivo) y toma el siguiente.
- Canal **sin cara y sin autor**: nunca menciones a personas reales como autores ni a otros canales.
- Solo clips de Pixabay (los elige `montar.py`). Nunca material de otros canales.
- **Máximo una publicación por canal y ejecución.** Si algo falla, no publiques a medias: registra el error y termina.
- Nunca imprimas tokens ni el contenido de `credenciales/`. No escribas en la salida estándar guiones completos ni notas:
  este repositorio es público y sus registros también.

## Pasos
1. **Contexto**: lee `datos/cerebro-adentro/01 Estrategia.md`, `datos/cerebro-adentro/02 Aprendizajes.md`, `datos/cola/temas.json` y las 5 notas más
   recientes de `datos/cerebro-adentro/Shorts/`.
2. **Tema**: el primer item `pendiente` de la cola **sin** `"formato": "largo"`. Si la cola tiene menos de 5 pendientes, añade 10 ideas
   nuevas al final siguiendo la fórmula de la estrategia y lo que funcione en `02 Aprendizajes.md` (no repitas temas ya hechos en `Shorts/`).
3. **Investiga** el tema en 2–3 fuentes médicas y apunta qué dato respalda cada una.
4. **Guion**: crea `datos/produccion/AAAA-MM-DD_HHMM_<slug>/guion.json` copiando la estructura de
   `datos/produccion/2026-11-21_muela/guion.json`:
   - Un bloque por cada idioma de `IDIOMAS`, todos con la **misma cantidad de líneas** (6–8), cada una ≤ 18 palabras
     (coreano y japonés: frases igual de cortas, ≤ 35 caracteres). Línea 1 = la pregunta del gancho.
     Penúltima = consecuencia práctica o dato sorpresa. Última = pregunta corta a comentarios.
   - El cierre «Síguenos…» lo añade el motor solo (no lo escribas en `lineas`). Solo si el tema de verdad puede salvar una vida
     (infarto, ictus, atragantamiento, alergia grave…) pon `"cierre"` en cada idioma, ≤ 12 palabras, p. ej.
     «Síguenos: saber esto a tiempo puede salvar una vida.» / «Follow us: knowing this in time can save a life.»
   - Español neutro latino (pajita/popote → usa «pajita»; evita vosotros). Inglés natural de EE. UU., no traducción literal.
     Alemán estándar de Alemania (tutea: «du»), danés estándar (tutea: «du»), coreano en registro cortés informal (-요),
     japonés en registro cortés sencillo (です/ます). Escribe cada idioma como lo diría un nativo, no traducción palabra a palabra;
     los términos médicos, los de uso común en ese país. Cifras escritas como se dicen en cada idioma.
     El `cierre` especial (si lo hay) también va en cada idioma.
   - Cifras escritas como se dicen («uno a tres días»), sin símbolos raros.
   - `hook` ≤ 8 palabras. `hi` = 2–4 palabras clave por idioma (en minúsculas, tal como aparecen).
   - `clips`: una búsqueda **en inglés** por línea, 1–2 palabras visuales y concretas (`"blood cells"`, `"brain"`, `"x-ray"`, `"skin"`,
     `"heart anatomy"`, `"bacteria"`, `"eye"`, `"dna"`). Evita palabras abstractas.
   - `titulo`: ≤ 100 caracteres con `#shorts` y 2 hashtags del tema. `fuentes`: lista con url, nivel y qué respalda.
5. **Produce**: `bash automatizacion/producir.sh datos/produccion/<carpeta>` (crea `entrega/<idioma>.mp4` de cada idioma de `IDIOMAS`).
6. **Control de calidad**:
   - Duración 20–48 s cada uno (incluye el cierre de ~4 s).
   - Extrae 4 fotogramas de cada video (`scripts/node_modules/ffmpeg-static/ffmpeg -ss T -i video -frames:v 1 -vf scale=360:-1 x.png`)
     y míralos con Read: textos legibles, nada tapado, y **el fondo tiene que ver con lo que se dice**. Si un clip no encaja, cambia esa
     búsqueda en `clips`, borra `clips.json` y vuelve a producir (máximo 2 veces).
7. **Publica** cada idioma en su canal:
   - Metadatos en `entrega/<idioma>.json`, escritos **en ese idioma** (hashtags también): `title`, `description` (2–3 frases con el dato clave, una línea en blanco y 3–5 hashtags; **nada más**: sin «voz generada por IA»,
     sin «Fuentes:» ni enlaces, sin créditos de clips ni de música —la música es CC0—; las fuentes van solo en `guion.json` y en la nota
     del cerebro), `tags`, `categoryId` `"27"` (Educación),
     `publishAt` null, `privacy` `"public"`, `synthetic` false (la voz de narrador no imita a una persona real y los clips son reales: no requiere etiqueta; ponlo en true solo si algún día hay imagen realista generada con IA, y añade `"ia_visual": true`).
   - Si `YT_AUDITORIA_OK` es `1` y existe `credenciales/youtube_token_<idioma>.json`: `python3 -I scripts/yt_upload.py
     credenciales/youtube_client_secret.json credenciales/youtube_token_<idioma>.json <video> <json>` y anota la URL.
     Sube **primero es y en**, luego los demás. **Rotación de cuota**: `python3 -I scripts/yt_turno.py` dice qué idiomas
     suben a YouTube en esta franja (es y en siempre; los demás por turnos). Un idioma sin turno no se sube a YouTube
     (`yt_upload.py` sale con código 3 «YouTube en rotación»): anótalo así en el registro y publícalo igual en Facebook e Instagram.
     Si YouTube responde que se acabó la cuota (`quotaExceeded`), no reintentes:
     anota «YouTube sin cuota» en el registro para ese idioma y sigue con Facebook e Instagram.
   - Si no: `bash automatizacion/aviso_youtube.sh <carpeta>` (sube los dos videos a un release privado de `datos` y avisa por correo
     en el issue «Pendientes de subir a YouTube» con los textos).
   - **Facebook** (independiente de YouTube): si existe `credenciales/facebook.json` y tiene ese idioma,
     `python3 -I scripts/fb_upload.py <idioma> <video> <json>` publica el Reel en la página de ese idioma y imprime la URL.
     Si falla, anota el error en el registro y sigue con el otro idioma.
   - **Instagram**: si ese idioma tiene `ig_id` en `credenciales/facebook.json`,
     `python3 -I scripts/ig_upload.py <idioma> <video> <json>` publica el Reel en la cuenta de ese idioma e imprime la URL.
   - Un idioma sin cuentas todavía (sin token de YouTube ni página en `facebook.json`) se produce igual pero no se publica:
     anótalo en el registro como «sin cuentas».
     Si falla, anota el error y sigue.
   - Cambia el item de la cola a `estado: publicado` con la fecha.
8. **Registra**:
   - Nota `datos/cerebro-adentro/Shorts/AAAA-MM-DD <Tema>.md` con la plantilla `datos/cerebro-adentro/Plantillas/Short.md`: fuentes con enlace y nivel,
     URLs y clips usados (de `clips.json`).
   - `datos/registro/AAAA-MM-DD.md`: sección `## Franja 12:00` o `## Franja 19:00` (exactamente así, el respaldo del cron la busca)
     con tema, duración, URLs o aviso, y problemas.
   - No hagas commit: el workflow guarda los cambios.
9. **Jueves, franja 19**: lee las notas con métricas y actualiza `datos/cerebro-adentro/02 Aprendizajes.md` con conclusiones que citen cifras.
