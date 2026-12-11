# Contenido de la web

Todo el texto de https://dainiergonzalezromero.github.io/ está en estos JSON. El diseño (las plantillas HTML) está en [`../build_site.py`](../build_site.py) y el estilo en `site/assets/css/style.css`.

## Flujo de trabajo

1. Edita el JSON que corresponda.
2. Regenera las páginas y míralas en local:
   ```bash
   python3 build_site.py
   python3 -m http.server 8765 --directory site   # abre http://localhost:8765
   ```
3. Haz commit de `content/` y de `site/*.html`, y luego push. La Action `pages.yml` vuelve a generar las páginas y las publica.

## Cómo se escriben los textos

- **Bilingüe:** `{"es": "…", "en": "…"}`. Si el texto es igual en los dos idiomas, basta con una cadena: `"CIITI 2025"`.
- **Mini-Markdown:** `**negrita**`, `*cursiva*` y `[texto](https://…)`. Los enlaces a otros sitios se abren en otra pestaña y los de `dainiergonzalezromero.github.io`, no. También se puede escribir HTML directamente.
- **Varios párrafos:** son una lista, porque JSON no admite saltos de línea dentro de un texto.
- **Comillas:** dentro de un texto usa “ ” tipográficas. Una `"` recta tendría que escribirse `\"`.

## Archivos

| Archivo | Página | Qué tiene |
|---|---|---|
| `site.json` | todas | nombre, correo, menú, redes sociales, pie y año del copyright |
| `home.json` | `index.html` | cabecera, logos, sobre mí, datos rápidos, líneas de investigación, contacto y mapa |
| `news.json` | `news.html` | noticias |
| `projects.json` | `projects.html` | tarjetas de proyectos |
| `publications.json` | `publications.html` | cifras de Google Scholar y lista de publicaciones |
| `experience.json` | `experience.html` | experiencia, formación y premios |

Cada página tiene `meta.title` y `meta.description` para Google y las redes sociales, y `subtitle` para el texto bajo el título.

### Noticias (`news.json` → `items`)

```json
{"date": "2027-03", "type": "paper", "text": {"es": "…", "en": "…"}}
```

- `date`: `"AAAA-MM"` muestra el mes abreviado (Ene/Jan…). `"AAAA"` muestra solo el año.
- Se ordenan solas por año, de la más nueva a la más vieja. Dentro de un mismo año se respeta el orden del archivo, así que pon arriba la más reciente.
- `type` fija el color, el icono y la etiqueta:

| type | etiqueta | color |
|---|---|---|
| `paper` | Paper | azul |
| `preprint` | Preprint | naranja |
| `talk` | Charla / Talk | rosa |
| `poster` | Póster / Poster | rosa |
| `teaching` | Docencia / Teaching | azul UNS |
| `award` | Premio / Award | dorado |
| `milestone` | Hito / Milestone | celeste CONICET |

- Opcionales: `"color": "#ff3228"`, `"icon": "fas fa-flask"` (iconos de [Font Awesome 6](https://fontawesome.com/search?o=r&m=free)) y `"tag": "CONICET"` (texto de la etiqueta).

### Publicaciones (`publications.json`)

- `scholar`: cifras que se copian a mano desde Google Scholar. `as_of` (`"AAAA-MM"`) genera “Datos a diciembre de 2026.”. Las barras de citas por año se escalan solas.
- `papers`: `year` es un número o `"preprint"`; los preprints van arriba. Se agrupan por año. Campos: `title`, `url`, `venue` y `color`, más los opcionales `authors` (usa `**D. González Romero**` para resaltar tu nombre), `doi` (sin `https://doi.org/`) y `citations`.
- Las cifras de las tarjetas del README del perfil están en `generate.py`, en el repositorio del perfil (`SCHOLAR`, `PAPERS` y `CITES_BY_YEAR`). Hay que actualizarlas en los dos sitios.

### Proyectos (`projects.json` → `items`)

`title`, `kicker` (la línea pequeña de arriba), `color`, `image` (en `site/assets/img/projects/`, 900×473), `image_alt`, `text`, `chips`, y los enlaces `web`, `code` y `paper` (cada uno opcional; el botón aparece solo si está).

### Experiencia y formación (`experience.json`)

```json
{"start": 2024, "end": "present", "color": "#0a7fc2", "what": {…}, "where": "…", "details": {…}}
```

`end` es un año, `"present"` (actualidad) o `"ongoing"` (en curso). Los dos últimos marcan el punto como actual. `details` e `icon` son opcionales.
