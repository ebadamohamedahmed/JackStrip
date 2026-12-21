# Third-party notices

JackStrip PRO's own source code is released under the MIT License (see `LICENSE`).
The portable Windows EXE also bundles these libraries, each under its own licence:

| Library | Licence | Project |
|---|---|---|
| PySide6 / Qt for Python (Qt 6) | LGPL-3.0 | https://www.qt.io/qt-for-python |
| pandas | BSD-3-Clause | https://pandas.pydata.org |
| NumPy | BSD-3-Clause (and bundled permissive licences) | https://numpy.org |
| openpyxl | MIT | https://openpyxl.readthedocs.io |
| PyInstaller bootloader | GPL-2.0 with bootloader exception (allows any licence for the bundled program) | https://pyinstaller.org |

**Qt / PySide6 (LGPL-3.0):** JackStrip uses Qt unmodified, as a library. You may replace the Qt / PySide6 libraries
used by JackStrip: run it from source (`pip install -r requirements.txt`, then `python main.py`) with your own
PySide6 build, or rebuild the EXE with `build_exe.bat`. The LGPL-3.0 text: https://www.gnu.org/licenses/lgpl-3.0.html

## Names and data
- "JackStrip PRO" and the JackStrip logo identify this project. The MIT License covers the code, not the right to
  present a modified version as the original JackStrip PRO.
- Manufacturer names (Canare, Canford, Bittree, …) are trademarks of their owners and are used only to identify the
  products a template fits. Template dimensions are factual measurements taken from the manufacturers' published
  documents, credited in each template's source field. JackStrip PRO is not affiliated with these manufacturers.
