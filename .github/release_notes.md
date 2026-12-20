**SqueakID** detects, counts and classifies rat ultrasonic vocalizations. Interface in Spanish, English and Portuguese.

**New in this version**
- **Graphics cards.** A new Ubuntu package for computers with an NVIDIA graphics card (`SqueakID_ubuntu_amd64_nvidia.deb`, driver 525 or later) analyses recordings more than 10 times faster, with the same results. The Windows installer uses the graphics card when it is faster than the processor. Option *Use the graphics card if there is one and it is faster than the processor* (on by default).
- **About SqueakID** button: version, date, author, lab, links and how to cite the program.
- The Raven selection tables include the name and the path of the recording (`Begin File`, `Begin Path`) and the type of call (`call_type`: 50 kHz or 22 kHz).
- When 50- and 22-kHz calls are analysed together, each recording gets a single selection table with both.
- All the results files (names, columns and notes) are in English, whatever the language of the program.
- New logo, also shown in the main window.

The models are the same as in 0.7.1.

| Computer | File |
|---|---|
| Windows 10/11 | `SqueakID_instalador.exe` |
| Mac with Apple chip (M1 or later) | `SqueakID_mac_apple_silicon.dmg` |
| Mac with Intel processor | `SqueakID_mac_intel.dmg` |
| Ubuntu 22.04 or later | `SqueakID_ubuntu_amd64.deb` |
| Ubuntu with an NVIDIA graphics card | `SqueakID_ubuntu_amd64_nvidia.deb` |

`modelos_usv.zip` (model files) is not needed to install the program.

Installation steps: https://marce10.github.io/SqueakID/ · Instrucciones en español: https://github.com/maRce10/SqueakID/blob/master/usv_app/README.md#instalación
