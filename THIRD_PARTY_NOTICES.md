# Third-party notices — Desktop Accounting App

Original project code owned by Noureddine SAADAOUI is licensed under GNU GPL v3 only (SPDX: GPL-3.0-only). Third-party dependencies and other resources retain their own licenses.

## Direct dependencies (source publication)

| Component | License identified | Upstream |
|---|---|---|
| PyQt5 | GPL-3.0 or Riverbank commercial license | https://riverbankcomputing.com/software/pyqt |
| SQLAlchemy | MIT | https://github.com/sqlalchemy/sqlalchemy |
| pandas | BSD-3-Clause | https://github.com/pandas-dev/pandas |
| NumPy | BSD-3-Clause | https://github.com/numpy/numpy |
| SciPy | BSD-3-Clause | https://github.com/scipy/scipy |
| ReportLab | BSD | https://pypi.org/project/reportlab/ |
| XlsxWriter | BSD-2-Clause | https://github.com/jmcnamara/XlsxWriter |
| openpyxl | MIT | https://openpyxl.readthedocs.io/ |
| matplotlib | PSF-derived Matplotlib license | https://matplotlib.org/stable/project/license.html |
| arabic-reshaper | MIT | https://github.com/mpcabd/python-arabic-reshaper |
| python-bidi | LGPL (check exact installed version) | https://github.com/MeirKriheli/python-bidi |
| python-dateutil | BSD-3-Clause / Apache-2.0 for relevant contributions | https://github.com/dateutil/dateutil |
| Pillow | MIT-CMU | https://github.com/python-pillow/Pillow |
| Werkzeug | BSD-3-Clause | https://github.com/pallets/werkzeug |
| python-dotenv | BSD-3-Clause | https://github.com/theskumar/python-dotenv |
| PyInstaller (build only) | GPL with distribution exception; certain files Apache-2.0 | https://pyinstaller.org/en/stable/license.html |

Qt and PyQt5 are separately licensed. PyQt5 is not LGPL. The GPL-compatible source license is selected here; this does not supply a commercial PyQt license.

**Binary release gate:** before distributing an executable or bundle, inventory the exact installed packages (including transitive dependencies and Qt plugins), preserve applicable license/attribution notices, comply with corresponding-source and other GPL/LGPL requirements where applicable and verify embedded font rights. PyInstaller's exception does not remove third-party obligations. No executable is distributed by this operation. Fonts found on the local operating system are not licensed by this project; use font files with verified redistribution and PDF-embedding rights.

The current source audit found no directly versioned font, image or executable assets matching the inspected extensions. This statement is not an inventory of future binary bundles.
