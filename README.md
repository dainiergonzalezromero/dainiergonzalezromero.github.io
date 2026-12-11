# dainiergonzalezromero.github.io

Código de mi web personal: https://dainiergonzalezromero.github.io/

- `content/`: todo el texto de la web, en JSON bilingüe (es/en). Aquí se edita. La guía de los campos está en [`content/README.md`](content/README.md).
- `build_site.py`: genera `site/*.html` a partir de `content/` (solo biblioteca estándar de Python).
- `site/`: lo que se publica (HTML generado, CSS, JS e imágenes).
- `.github/workflows/pages.yml`: en cada push vuelve a generar la web y la publica en GitHub Pages.

```bash
python3 build_site.py
python3 -m http.server 8765 --directory site   # vista previa en http://localhost:8765
```

El README animado del perfil está en el repositorio [dainiergonzalezromero](https://github.com/dainiergonzalezromero/dainiergonzalezromero).
