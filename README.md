# Isaac: recuperar sonidos del Rebirth en Repentance

Si tienes **The Binding of Isaac: Repentance** pero no el DLC **Afterbirth**, falta el archivo `resources/packed/afterbirth.a` y el juego no encuentra unos 220 sonidos (`Failed to open sample` en `log.txt`).

Muchos de esos sonidos están en el `sfx.a` del Rebirth base, solo que con otro nombre. Estos scripts los sacan y los colocan donde Repentance los busca. En mi instalación recuperan **92 de 219**; el resto es exclusivo de Afterbirth.

> El repo no incluye ningún archivo del juego. Los sonidos se sacan de tu propia instalación.

## Requisitos

- Python 3
- The Binding of Isaac: Rebirth con Repentance (Steam, Windows)

## Uso

1. Copia `resources/packed/sfx.a` del juego a `extraccion/resources/packed/sfx.a`.
2. Guarda en `faltan.txt` las rutas que fallan. Salen de las líneas `Failed to open sample "..."` del archivo `Documents/My Games/Binding of Isaac Repentance/log.txt`.
3. Desempaqueta:

   ```
   python desempaquetar.py extraccion/resources/packed/sfx.a "<juego>/tools/ResourceExtractor/filelist.txt" extraido faltan.txt
   ```

4. Copia cada sonido encontrado a `<juego>/resources/sfx/<ruta que pide el juego>`. Por ejemplo, `sfx/Feedback/1 up theremin.wav` va a `resources/sfx/Feedback/1 up theremin.wav`.

   Tienen que ir **sueltos en `resources`**. Si van dentro de un mod en `mods/`, el juego no los carga al arrancar.

5. Abre el juego y comprueba en `log.txt` que han bajado los `Failed to open sample`.

## Scripts

- `desempaquetar.py`: extrae archivos `.a` en modo 0 (sonidos y gráficos del Rebirth).
- `leer_xml.py`: saca un archivo concreto de los `.a` en modo 2 (MiniZ + ISAAC), como `resources/sounds.xml` de `afterbirthp.a`. El modo 1 (LZW) todavía no funciona.

## Créditos

El formato de los archivos `.a` está documentado en [Gibbed.Rebirth](https://github.com/gibbed/Gibbed.Rebirth) de Rick (licencia zlib). Estos scripts son una adaptación a Python.
