# magnet-microdrop-plugin

[![Copier](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/copier-org/copier/master/img/badge/badge-grayscale-inverted-border-orange.json)](https://github.com/copier-org/copier)
[![Template](https://img.shields.io/badge/template-microdrop--plugin--template%40v0.1.1-blue)](https://github.com/Blue-Ocean-Technologies-Inc/microdrop-plugin-template)

MicroDrop magnet/Z-Stage peripheral plugin, packaged as an installable conda
package. The Z-Stage is a motor stage that raises a magnet to the chip and
lowers it again, by hand or from the steps of a protocol.

## Install

In MicroDrop, open **Tools ▸ Manage Plugins…**, click **Install Plugin…** and
pick `magnet-microdrop-plugin`.

## Using the magnet in MicroDrop

Open **Help ▸ Tutorials ▸ Magnet (Z-Stage) Tutorial...** for the walkthrough,
interactive examples and troubleshooting. In short:

- **Connect.** Plug in the board over USB and open **View ▸ Peripherals UI Dock
  Pane**. A yellow dot means click to search, green means connected, and grey
  means disconnected with a search running. **Tools ▸ Peripherals ▸
  Z-Stage ▸ Search Connection** also starts a search.
- **Move by hand.** Use **Up**, **Down**, **Home** or **Set Position** (0.5 to
  28.0 mm). Realtime mode can be off. The position is read when the board
  connects. Click **Home** first to start from a known height.
- **Set the heights.** Open **Edit ▸ Preferences... ▸ Peripheral Settings ▸
  Z-Stage Config**. The defaults are 0.5 mm down and 23.0 mm up. Apply changes
  with the board connected, or they do not reach it.
- **Use it in a protocol.** Tick **Set Magnet** and **Magnet** to raise the
  magnet. Tick **Set Magnet** alone to retract it. A step without **Set Magnet**
  leaves the stage where it is. **Magnet Height (mm)** set to *Default* uses the
  up height from the preferences.
- **Wait for the stage.** A step waits up to 10 s for the move. Change this in
  **Edit ▸ Preferences... ▸ Protocol Settings**, row **Set Magnet**; 0 means do
  not wait. Preview Mode moves nothing.
- **Update the board.** **Tools ▸ Peripherals ▸ Z-Stage ▸ Upload Firmware...**
  flashes the bundled firmware.

## Packages

- `peripheral_controller/` — backend board driver (connection monitor,
  Z-Stage state setter, dramatiq serial proxy).
- `peripherals_ui/` — Z-Stage status/controls dock pane, status-bar icon,
  Peripheral Settings preferences pane, firmware dialog and the tutorial.
- `peripheral_protocol_controls/` — magnet/Z-Stage protocol columns.

`microdrop_plugin.toml` declares the two toggleable plugin groups
(`zstage_ui`, `zstage_backend`); MicroDrop discovers it through the
`microdrop.plugins` entry point. See `docs/PLUGIN_DEVELOPMENT.md` in the
MicroDrop source tree for the plugin model.

## Build

```bash
pixi build
```

(uses `pixi-build-python`; the wheel force-includes the manifest as package
data of `peripheral_controller`).

The tutorial's source is `peripherals_ui/resources/magnet.src.html`. After
editing it, rebuild `magnet.html` with the tutorial kit in the MicroDrop source
(`examples/tutorials/README.md`) and commit both files.
