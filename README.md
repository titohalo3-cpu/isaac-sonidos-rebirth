# Isaac: recuperar sonidos del Rebirth en Repentance

> **Resumen sincero:** esto es un parche parcial. Si te faltan Afterbirth o Afterbirth+, **la única solución completa es comprarlos**. Estos scripts solo devuelven una parte de los sonidos; los gráficos y animaciones rotos no tienen arreglo sin el DLC.

## Lo que me pasó

Tenía The Binding of Isaac: Rebirth con Repentance y Repentance+, pero no Afterbirth ni Afterbirth+. Esto es lo que pasaba:

- **Mods de descripciones de objetos (External Item Descriptions):** funcionaban, pero el juego tenía animaciones rotas y le faltaban sonidos. Al principio pensé que la culpa era de los mods.
- **Reinstalar y verificar archivos** en Steam no cambiaba nada.
- **Con Repentance y Repentance+ activados a la vez** el juego no arrancaba.
- **El Rebirth solo** se veía y sonaba bien, pero no admite mods de Lua, así que no tenía descripciones de objetos.

En `Documents/My Games/Binding of Isaac Repentance/log.txt` salía `Failed to open resources/packed/afterbirth.a`, seguido de cientos de `Failed to open sample`. **El problema no eran los mods:** faltaba el DLC Afterbirth, que Repentance necesita para funcionar bien.

Lo que conseguí sin comprar nada:

| | Antes | Después |
|---|---|---|
| Sonidos que fallan | 220 | 127 |
| Gráficos y animaciones que faltan | 609 | 609 |

- Los 127 sonidos que quedan son exclusivos de Afterbirth y no están en ningún archivo del Rebirth.
- Revisé los 609 gráficos uno a uno contra los archivos del Rebirth y ninguno está. Por eso, por ejemplo, las monedas parpadean.
- Los FPS no tienen nada que ver: el motor del juego está limitado a 60.

**Conclusión:** comprar el pack «The Binding of Isaac: Rebirth Complete Bundle» en Steam, que solo cobra los DLC que te falten. Es lo único que lo arregla todo. Estos scripts sirven para jugar mientras tanto con algo más de sonido, o para aprender cómo están hechos los archivos `.a` del juego.

## Qué hacen los scripts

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
