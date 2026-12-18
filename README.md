# ESP32-S3 N16R8 dev board: corrected pinout

Some online sources have incorrectly identified pins for the Lonely Binary
ESP32-S3 N16R8 16 megabyte (MB) Gold Edition development board. This board
has an ESP32-S3-WROOM-1U module with 16 MB of flash, 8 MB of octal pseudo-static random-access memory (PSRAM) and a `U.FL` antenna
connector, two pin headers, and two Universal Serial Bus (USB) Type-C ports,
one through a universal asynchronous receiver-transmitter (UART) bridge and
one to the chip's native USB.

An older pinout diagram circulating for this board describes a 42-pin layout
and labels the analog-to-digital converter (ADC), real-time clock (RTC) and
general-purpose input/output (GPIO) functions of each pin. Some of those
labels are wrong, and the count is too: the board has two 22-pin headers, 44
holes in all. This repository redraws the diagram from a pin table, corrects
the labels, and lists every correction below so each one can be checked
against Espressif's documentation.

Lonely Binary's current version, sampled on 12/18/2026, shows less of a
descriptor for each pin and is not as usable as this diagram:
[learn.lonelybinary.com/3d/esp32-s3](https://learn.lonelybinary.com/3d/esp32-s3).
Its pin table, at
[learn.lonelybinary.com/pinouts/esp32-s3](https://learn.lonelybinary.com/pinouts/esp32-s3),
agrees with the hole count and with the PSRAM, red-green-blue (RGB)
light-emitting diode (LED), GPIO45 and GPIO3 corrections below. It does not give ADC channel numbers or the UART0
flow-control pins, so those corrections rest on Espressif's datasheet alone.

This is an independent project, not affiliated with or endorsed by the board's
vendor or by Espressif. The vendor is named only to identify the board; the
vendor's own image is not reproduced here.

![Corrected pinout](pinout.svg)

A small white circle on a label marks a value that differs from the older
diagram.

## Files

- `pinout.csv`: the pin table, one row per label. This is the source of truth.
- `tools/make_pinout.py`: draws `pinout.svg` from the table. Python 3 standard
  library only.
- `pinout.svg`: the diagram, generated. Do not edit it by hand.

To regenerate after changing the table:

```
python tools/make_pinout.py pinout.csv pinout.svg
```

The column meanings are in the script's header.

## Corrections

Sources: the *ESP32-S3 Series Datasheet* (pin overview, the digital and
analog pin function tables, and the strapping pin section),
and the *ESP32-S3-WROOM-1/1U Datasheet* for the module's pin use.

| Pin | Corrected label | Why |
|---|---|---|
| GPIO1 | `TOUCH1`, `ADC1_0` | Touch channel 1, ADC1 channel 0. |
| GPIO2 | `TOUCH2`, `ADC1_1` | Touch channel 2, ADC1 channel 1. |
| GPIO11 to GPIO14 | `ADC2_0` to `ADC2_3` | ADC2 channels 0 to 3. |
| GPIO15 to GPIO18 | `ADC2_4` to `ADC2_7` | ADC2 channels 4 to 7. |
| GPIO16 | `U0CTS` | UART0 clear-to-send. GPIO15 is `U0RTS`. |
| GPIO3 | `JTAG_SEL` added | GPIO3 is a strapping pin: it selects the Joint Test Action Group (JTAG) signal source at reset. |
| GPIO45 | `VDD_SPI`, not `VSPI` | GPIO45 is the strapping pin that selects the VDD_SPI flash supply voltage. |
| GPIO35, GPIO36, GPIO37 | `PSRAM` added | On modules with octal PSRAM (the R8 in N16R8) these pins are wired to the PSRAM inside the module and cannot be used. The serial peripheral interface (SPI) functions are shown for reference only. |
| GPIO38 | `RGB_LED` removed | The RGB LED is not on GPIO38. |
| GPIO48 | `RGB_LED` added | The board's silkscreen reads `RGB@IO48`. |

## Notes for use

- ADC2 is shared with Wi-Fi, and its reads can fail while Wi-Fi is running.
  Prefer ADC1 (GPIO1 to GPIO10).
- GPIO0, GPIO3, GPIO45 and GPIO46 are strapping pins. Keep anything attached
  to them from pulling them to the wrong level at reset.
- GPIO19 and GPIO20 are the native USB data lines. Using them as GPIO
  disconnects the USB port that is wired to them.
- In the Arduino integrated development environment (IDE), select the
  ESP32S3 Dev Module with PSRAM set to `OPI PSRAM` and flash size 16 MB.

## License

The script is under the Massachusetts Institute of Technology (MIT) License.
The pin table, the diagram and the documentation are under the Creative
Commons Attribution 4.0 International License (CC BY 4.0). See `LICENSE`.

Abbreviations are listed in `acronyms.md`.
