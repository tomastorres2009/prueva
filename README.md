# Onda

Escritorio propio de Tomás Torres, para el celular y para la PC. El nombre y el logo son provisorios.

- **Celular:** [descargar el APK](https://github.com/tomastorres2009/prueva/raw/onda/descargas/onda-celular.apk) (versión 0.2). El código está en `celular/`.
- **PC:** sistema basado en Debian 13 con KDE (versión 0.31). La receta de la ISO está en `pc/`.

## Armar la ISO

`.github/workflows/onda-iso.yml` la arma en GitHub cuando se toca **Run workflow**. Para que aparezca ese botón, el archivo tiene que estar también en la rama principal.

## Lo que no viene adentro

Chrome, VS Code y Claude son de sus dueños y no se pueden repartir: Onda los pone con un toque desde su sitio oficial. El driver de NVIDIA va sin cambios, con su acuerdo.

## Antes de probarla

- Copiar los archivos importantes y guardar la clave de recuperación de BitLocker.
- Con Secure Boot prendido, el driver de NVIDIA no carga hasta tocar «Arreglar» en Bienvenida.
- Probar primero desde la USB, sin instalar.

La firma de la app no está en este repositorio.
