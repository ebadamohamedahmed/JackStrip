"""JackStrip smoke tests — headless (Qt offscreen).

Run from the repository root:
    python -m pytest tests -q        (or)        python tests/test_smoke.py
They check the logic that decides what ends up on paper: span repair, merge rules,
project/Excel loading robustness, and printed geometry in millimetres.
"""
import json
import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
os.environ.pop('JACKSTRIP_LOCAL', None)          # tests check the GitHub edition
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.chdir(tempfile.mkdtemp())          # keep any template-library file out of the repo
from PySide6.QtCore import QSettings  # noqa: E402
QSettings.setPath(QSettings.IniFormat, QSettings.UserScope, os.getcwd())   # calibration store → temp

import main as M                                                   # noqa: E402
_APPDIR = tempfile.mkdtemp(); _USERDIR = tempfile.mkdtemp()
M.app_dir = lambda: _APPDIR              # library is stored next to the program → temp folder in tests
M._user_data_dir = lambda: _USERDIR
from PySide6.QtCore import Qt, QSizeF                              # noqa: E402
from PySide6.QtGui import QFont, QPageLayout, QPageSize, QPainter  # noqa: E402
from PySide6.QtPrintSupport import QPrinter                        # noqa: E402
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox  # noqa: E402

APP = QApplication.instance() or QApplication(sys.argv)
M.apply_theme(APP)
MSGS = []
QMessageBox.information = staticmethod(lambda *a, **k: MSGS.append(('info', a[2] if len(a) > 2 else '')))
QMessageBox.warning = staticmethod(lambda *a, **k: MSGS.append(('warn', a[2] if len(a) > 2 else '')))
QMessageBox.critical = staticmethod(lambda *a, **k: MSGS.append(('crit', a[2] if len(a) > 2 else '')))
QMessageBox.question = staticmethod(lambda *a, **k: QMessageBox.Discard)


def _window():
    w = M.JackStripApp(); w.resize(1440, 900); w.show(); APP.processEvents()
    return w


BANTAM = {'ports': 48, 'rows': 2, 'category': 'Audio', 'label_width': 7.5, 'label_height': 8.0, 'spacing': 7.94,
          'total_length': 415.0, 'center_gap': 12.7, 'side_margin': 10.6, 'confidence': 'measured', 'source': 'test panel'}


def _bantam(w):
    t = w.bays[0]; w.library['Ebada Bantam 48 TT 2x48'] = dict(BANTAM); t.combo_refresh()
    t.cmb_mod.setCurrentText('AVP Bantam 2x48 2RU (AP/TP-B248E2)'); t.cmb_mod.setCurrentText('Ebada Bantam 48 TT 2x48'); APP.processEvents()
    t.canvas.repaint()
    return t, t.canvas


def test_normalize_spans():
    arr = [2, 1, 0] + [1] * 93
    M.normalize_spans(arr, 3)
    assert arr[:3] == [2, 0, 1]
    arr = [30] + [1] * 95
    M.normalize_spans(arr, 48, 24)          # never across the centre gap
    assert arr[0] == 24 and arr[24] == 1


def test_merge_split_and_gap_rule():
    w = _window(); t, c = _bantam(w)
    c.clear_selection(); c.sel_a1.update({22, 23, 24, 25}); MSGS.clear(); t.mrg()
    assert c.A_l1_sp[22] == 1 and c.A_l1_sp[24] == 1
    assert any('centre gap' in m[1] for m in MSGS)
    c.clear_selection(); c.sel_a1.update({2, 3, 4}); t.mrg()
    assert c.A_l1_sp[2:5] == [3, 0, 0]
    c.clear_selection(); c.sel_a1.add(2); t.splt()
    assert c.A_l1_sp[2:5] == [1, 1, 1]
    w.close()


def test_open_short_project_and_bay_limit():
    w = _window()
    proj = {'version': '9.5', 'bays': [{'mod': 'Ebada Bantam 48 TT 2x48', 'pc': 48, 'rc': 2, 'cg': 12.7, 'sp': 7.94,
                                        'lw': 7.5, 'lh': 8.0, 'sm': 10.6, 'A1_txt': ['X'] * 10, 'A1_sp': [5, 0, 0]}] * 25}
    fp = os.path.abspath('short.jackstrip'); json.dump(proj, open(fp, 'w'))
    QFileDialog.getOpenFileName = staticmethod(lambda *a, **k: (fp, ''))
    MSGS.clear(); w.op_p(); APP.processEvents()
    assert len(w.bays) == M.MAX_BAYS
    c = w.bays[0].canvas
    assert len(c.A_l1_txt) == 96 and c.A_l1_txt[20] == '' and c.A_l1_sp[:6] == [5, 0, 0, 0, 0, 1]
    assert w.bays[0].cmb_mod.currentText() == 'Ebada Bantam 48 TT 2x48'
    w.close()


def test_excel_import_tolerates_blanks():
    import pandas as pd
    w = _window()
    xp = os.path.abspath('in.xlsx')
    with pd.ExcelWriter(xp, engine='openpyxl') as xw:
        pd.DataFrame({'Port #': ['J01', 'J02', 'J03'], 'A Mode (1/2)': [2, None, 1], 'A Color': ['#FF0000', None, '#00FF00'],
                      'A L1 Txt': ['VTR', None, 12], 'A L1 Spn': [2, None, 1], 'A L1 Sz': [None, 8, 0],
                      'A L1 Bld': [True, None, False]}).to_excel(xw, sheet_name='PB_01', index=False)
        pd.DataFrame({'Parameter': ['Model', 'Ports', 'Rows', 'Gap'],
                      'Value': ['Canare 32MD-ST Mid-Size 2x32', 32, 1, 0]}).to_excel(xw, sheet_name='Params_01', index=False)
    QFileDialog.getOpenFileName = staticmethod(lambda *a, **k: (xp, ''))
    MSGS.clear(); w.imp_x(); APP.processEvents()
    assert not any(m[0] == 'crit' for m in MSGS), MSGS
    c = w.bays[0].canvas
    assert c.ports_count == 32 and c.rows_count == 1
    assert c.A_l1_txt[:3] == ['VTR', '', '12'] and c.A_l1_sp[:3] == [2, 0, 1] and c.A_mod[2] == 1
    w.close()


def _print_rects(w, page_size, orientation):
    pr = QPrinter(QPrinter.HighResolution); pr.setOutputFormat(QPrinter.PdfFormat)
    pr.setOutputFileName(os.path.abspath('out.pdf')); pr.setPageSize(page_size); pr.setPageOrientation(orientation)
    rects, orig = [], QPainter.drawRect

    def rec(self, *a):
        if a and hasattr(a[0], 'x') and self.device() is pr:
            rects.append((self.pen().style(), a[0]))
        return orig(self, *a)
    QPainter.drawRect = rec
    try:
        w._overflow_warned = True; w._prv_dlg = None; w.r_pr(pr)
    finally:
        QPainter.drawRect = orig
    return pr, rects


def test_print_right_half_inside_cut_line():
    w = _window(); _bantam(w)
    pr, rects = _print_rects(w, QPageSize(QPageSize.A4), QPageLayout.Landscape)
    mx = pr.logicalDpiX() / 25.4
    dashed = [r for s, r in rects if s == Qt.DashLine]
    solid = [r for s, r in rects if s != Qt.DashLine]
    right = dashed[2]                                    # left-A, left-B, right-A, right-B
    inside = [r for r in solid if abs(r.top() - right.top()) < 1 and r.left() >= right.left() - 1]
    assert all(r.right() <= right.right() + 0.5 for r in inside)
    first = min(inside, key=lambda r: r.left())
    assert abs((first.left() - right.left()) / mx - (10.6 + (7.94 - 7.5) / 2)) < 0.05
    w.close()


def test_print_single_strip_keeps_centre_gap():
    w = _window(); _bantam(w)
    pr, rects = _print_rects(w, QPageSize(QSizeF(520, 300), QPageSize.Millimeter, 'wide'), QPageLayout.Portrait)
    mx = pr.logicalDpiX() / 25.4
    strip = [r for s, r in rects if s == Qt.DashLine][0]
    row = sorted([r for s, r in rects if s != Qt.DashLine and abs(r.top() - strip.top()) < 1], key=lambda r: r.left())
    assert abs((row[24].left() - row[23].left()) / mx - (7.94 + 12.7)) < 0.05
    assert abs(strip.width() / mx - 415.0) < 0.1
    w.close()


def test_point_size_is_physical_on_printer():
    pr = QPrinter(QPrinter.HighResolution); pr.setOutputFormat(QPrinter.PdfFormat); pr.setOutputFileName(os.path.abspath('pt.pdf'))
    f = QFont('DejaVu Sans'); f.setPointSizeF(72)
    qp = QPainter(pr); qp.setFont(f); px = qp.fontInfo().pixelSize(); qp.end()
    assert abs(px / (pr.logicalDpiY() / 25.4) - 25.4) < 0.2


def test_verified_templates_are_consistent():
    for name, t in M.VERIFIED_TEMPLATES.items():
        if t.get('jack_x'):                          # irregular panel: a position for every jack
            assert M.clean_jack_x(t['jack_x'], t['ports'], t['total_length']) == t['jack_x'], name
            assert min(b - a for a, b in zip(t['jack_x'], t['jack_x'][1:])) >= t['label_width'] - 0.001, name
            assert t.get('source') and t.get('verified') is True, name
            continue
        span = t['ports'] * t['spacing'] + t.get('center_gap', 0.0) + t['side_margin'] + t.get('right_margin', t['side_margin'])
        assert abs(span - t['total_length']) < 0.01 and M.edge_overhang(t['spacing'], t['label_width'], t['side_margin']) == 0, name
        assert t.get('source') and t.get('verified') is True, name


def test_calibration_math_and_storage():
    sx, sy = M.set_calibration('Test Printer', 198.4, 150.6)
    assert abs(sx - 200 / 198.4) < 1e-9 and abs(sy - 150 / 150.6) < 1e-9
    c = M.get_calibration('Test Printer')
    assert c and abs(c['sx'] - sx) < 1e-9 and c['meas_x'] == 198.4
    try:
        M.set_calibration('Test Printer', 189.0, 150.0)        # 5.8 % → must be refused
        assert False, 'over-limit calibration accepted'
    except ValueError:
        pass
    M.clear_calibration('Test Printer')
    assert M.get_calibration('Test Printer') is None


def test_pdf_output_is_never_corrected():
    pr = QPrinter(QPrinter.HighResolution); pr.setOutputFormat(QPrinter.PdfFormat)
    assert M.calibration_for(pr)[:2] == (1.0, 1.0)


def test_calibration_is_applied_to_print_geometry():
    w = _window(); _bantam(w)
    orig = M.calibration_for
    M.calibration_for = lambda ptr: (1.01, 0.99, 'test')
    try:
        pr, rects = _print_rects(w, QPageSize(QSizeF(520, 300), QPageSize.Millimeter, 'wide'), QPageLayout.Portrait)
    finally:
        M.calibration_for = orig
    mx = pr.logicalDpiX() / 25.4; my = pr.logicalDpiY() / 25.4
    strip = [r for s, r in rects if s == Qt.DashLine][0]
    assert abs(strip.width() / mx - 415.0 * 1.01) < 0.1          # X stretched by the correction
    assert abs(strip.height() / my - 8.0 * 0.99) < 0.05           # Y shrunk by the correction
    w.close()


def test_confidence_levels():
    assert M.template_confidence(M.VERIFIED_TEMPLATES['Canare 24DV 1RU - 24ch WECO']) == 'manufacturer'
    assert M.template_confidence(M.DEFAULT_TEMPLATES['Neutrik NYS-SPP-L1 2x24']) == 'measured'
    assert M.template_confidence({'ports': 8}) == 'estimated'          # unknown provenance
    w = _window(); t = w.bays[0]
    t.cmb_mod.setCurrentText('Canare 24DV 1RU - 24ch WECO'); APP.processEvents()
    assert t.canvas.confidence == 'manufacturer' and not w.untrusted_bays()
    d = M.FineTuneDialog(17.0, 6.2, 17.0, 0.0, 9.0, confidence='manufacturer', source='x')
    assert d.result_confidence()[0] == 'manufacturer'                 # untouched
    d.p_spin.setValue(17.2)
    d.conf_combo.setCurrentIndex(1)                                   # estimated
    assert d.result_confidence()[0] == 'modified'                     # changed without a measurement
    d.conf_combo.setCurrentIndex(0); d.src_edit.setText('Caliper, 18-12-2026')
    assert d.result_confidence() == ('measured', 'Caliper, 18-12-2026')
    t.canvas.confidence = 'estimated'
    assert len(w.untrusted_bays()) == 1
    w.close()


def test_confidence_saved_and_derived_for_old_files():
    w = _window(); t = w.bays[0]
    t.cmb_mod.setCurrentText('Canare 32MD-ST 1RU - 32ch Mini-WECO'); APP.processEvents()
    t.canvas.confidence, t.canvas.conf_source = 'measured', 'Caliper test'
    fp = os.path.abspath('conf.jackstrip')
    QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (fp, ''))
    QFileDialog.getOpenFileName = staticmethod(lambda *a, **k: (fp, ''))
    w.sv_p(); w.op_p(); APP.processEvents()
    c = w.bays[0].canvas
    assert (c.confidence, c.conf_source) == ('measured', 'Caliper test')
    d = json.load(open(fp)); [b.pop('conf') for b in d['bays']]; [b.pop('src') for b in d['bays']]
    json.dump(d, open(fp, 'w'))                                       # simulate a V9.6 file
    w.op_p(); APP.processEvents()
    assert w.bays[0].canvas.confidence == 'manufacturer'             # dims equal the Canare template
    w.close()


def test_library_file_stores_only_custom_templates():
    lib = M.load_library(); lib['My Panel'] = {'ports': 8, 'rows': 1, 'spacing': 10.0}
    M.save_library(lib)
    saved = M.decrypt_data(open(os.path.join(_APPDIR, M.ENCRYPTED_DB_FILE), encoding='utf-8').read())
    assert list(saved) == ['My Panel']
    assert 'Canare 24DV 1RU - 24ch WECO' in M.load_library()


def test_library_lives_next_to_program_not_current_folder():
    lib_file = os.path.join(_APPDIR, M.ENCRYPTED_DB_FILE)
    for f in (lib_file, lib_file + '.bak'):
        if os.path.exists(f): os.remove(f)
    # a pre-V9.8 library in the current folder is still found …
    legacy = os.path.join(os.getcwd(), M.ENCRYPTED_DB_FILE)
    open(legacy, 'w', encoding='utf-8').write(M.encrypt_data({'Old Panel': {'ports': 4, 'rows': 1, 'spacing': 9.0}}))
    lib = M.load_library()
    assert 'Old Panel' in lib and M.LIBRARY_PATH_USED == legacy
    # … and the next save moves it next to the program, keeping a backup of the previous file
    lib['New Panel'] = {'ports': 2, 'rows': 1, 'spacing': 9.0}
    assert M.save_library(lib) == lib_file
    M.save_library(lib)
    assert os.path.exists(lib_file + '.bak')
    os.remove(legacy)
    other = tempfile.mkdtemp(); here = os.getcwd(); os.chdir(other)   # e.g. project opened by double-click
    try:
        assert {'Old Panel', 'New Panel'} <= set(M.load_library())
    finally:
        os.chdir(here)


def test_v98_manufacturer_templates():
    canford = {k: v for k, v in M.VERIFIED_TEMPLATES.items() if k.startswith('Canford')}
    assert len(canford) == 11 + 38
    b = canford['Canford Bantam jackfield 1U 2x48 mono-pitch, centre-space (45-4150)']
    assert (b['spacing'], b['center_gap'], b['side_margin'], b['total_length'], b['label_height']) == (8.7, 5.09, 4.95, 432.59, 8.0)
    t6 = canford['Canford microMUSA 12G UHD 1U 2x24 (48-4501)']
    assert (t6['ports'], t6['rows'], t6['spacing'], t6['total_length'], t6['label_height'], t6['side_margin']) == \
        (24, 2, 18.4, 444.0, 5.0, 1.2)
    t = canford['Canford MUSA 3G HD 1U 2x32 / microMUSA (48-4381/4383)']
    assert (t['ports'], t['rows'], t['spacing'], t['total_length'], t['label_height'], t['side_margin']) == \
        (32, 2, 13.8, 444.0, 5.0, 1.2)
    t = canford['Canford MUSA 3G HD 2U 2x24 (48-4348/4349)']
    assert (t['spacing'], t['total_length'], t['label_height'], t['side_margin']) == (16.68, 432.0, 7.5, 15.84)
    assert M.VERIFIED_TEMPLATES['Canare MJ2-M32-1.5U jack panel - 32ch Mini-WECO']['label_height'] == 16.7
    for n in M.VERIFIED_TEMPLATES:
        assert M.template_confidence(M.DEFAULT_TEMPLATES[n]) == 'manufacturer', n


def test_v99_bittree_templates():
    bt = {k: v for k, v in M.VERIFIED_TEMPLATES.items() if k.startswith('Bittree')}
    assert len(bt) == 34
    t = bt['Bittree 968 / PS96DB25i 2x48 TT 1RU (DS250-10)']
    assert (t['ports'], t['rows'], t['spacing'], t['total_length'], t['label_height']) == (48, 2, 8.509, 420.624, 5.59)
    t = bt['Bittree Mini-WECo 2x32 2RU (DS870-10)']
    assert (t['ports'], t['spacing'], t['label_height'], t['category']) == (32, 13.081, 19.05, 'Video')
    assert bt['Bittree PS48DB25F 2x24 TT desktop (DS800-04)']['total_length'] == 228.6
    for n, t in bt.items():
        assert ('Bittree designation strip template' in t['source'] or 'Bittree panel drawing' in t['source']) and t['rows'] in (1, 2, 3), n


def test_v911_neutrik_templates():
    nt = {k: v for k, v in M.VERIFIED_TEMPLATES.items() if k.startswith('Neutrik')}
    assert len(nt) == 9 and len(M.VERIFIED_TEMPLATES) >= 69
    # first / last jack centre measured from the strip ends, as stored in Neutrik's .ppd files
    for n, first in (('Neutrik / Rean LA48-70 2x24', 17.3), ('Neutrik / Rean RPM48 2x24', 15.0), ('Neutrik NPPA-TT-32 2x16', 19.5)):
        t = nt[n]
        assert abs(t['side_margin'] + t['spacing'] / 2 - first) < 0.001 and t['rows'] == 2, n
        assert 'Neutrik Patchlabel 1.0' in t['source'] and M.template_confidence(t) == 'manufacturer', n


def test_v912_avp_templates():
    avp = {k: v for k, v in M.VERIFIED_TEMPLATES.items() if k.startswith('AVP') and '.dxf' in v['source']}
    assert len(avp) == 15
    # strip end -> first jack as printed on the drawings (inches)
    for n, first in (('AVP WECO / longframe 2x26 1RU (E1)', .938), ('AVP WECO / longframe 2x28 2RU (E2)', .4625),
                     ('AVP Mini-WECO 3x32 2RU (AV-D332E2)', 1.0), ('AVP Bantam 2x48 2RU (AP/TP-B248E2)', .604),
                     ('AVP Micro video 2x48 1RU (AV-K248E1)', .76)):
        t = avp[n]; assert abs(t['side_margin'] + t['spacing'] / 2 - first * 25.4) < 0.05, n
        assert 'AVP Designation Layout Drawing' in t['source'] and M.template_confidence(t) == 'manufacturer'
    assert avp['AVP Mini-WECO 3x32 2RU (AV-D332E2)']['rows'] == 3


def test_v912_templates_measured_on_drawings():
    w = _window(); t = w.bays[0]; c = t.canvas
    for name, first, last, total in (('Neutrik NYS-SPP-L1 2x24', 10.24, 6.21, 430.45),
                                     ('Switchcraft StudioPatch 9625 2x24 - left half (J01-J24)', 6.70, 4.317, 209.6),
                                     ('Switchcraft StudioPatch 9625 2x24 - right half (J25-J48)', 4.317, 6.70, 209.6)):
        t.cmb_mod.setCurrentText(name); APP.processEvents()
        assert c.panel_model == name and c.confidence == 'measured' and c.conf_source
        assert abs(c.jack_mm(0) - first) < 0.02 and abs(total - c.jack_mm(23) - last) < 0.02 and abs(c.strip_mm() - total) < 0.01, name
        pr, rects = _print_rects(w, QPageSize(QSizeF(520, 400), QPageSize.Millimeter, 'big'), QPageLayout.Portrait)
        mx = pr.logicalDpiX() / 25.4; strip = [r for s, r in rects if s == Qt.DashLine][0]
        assert abs(strip.width() / mx - total) < 0.05
        assert all(r.right() <= strip.right() + 0.5 for s, r in rects if s != Qt.DashLine), name
    w.close()


# jack centres (mm from the strip start) spot-checked against the .ppd files: first, 24th/12th, next, last, strip length
NEUTRIK_X = {
    'Neutrik / Rean XPM96 2x48': (2.2, 200.5, 217.5, 415.8, 418.0),
    'Neutrik NPPA-TT 2x48': (16.83, 213.93, 231.63, 428.73, 444.0),
    'Neutrik NPP-TB 2x24': (6.9, 200.2, 219.8, 413.1, 420.0),
    'Neutrik NPP-TT 2x48': (2.93, 204.1, 215.9, 417.1, 420.0),
    'Neutrik / Rean MA96 2x48': (15.03, 216.0, 228.0, 429.0, 444.0),
    'Neutrik / Rean NYS-SPP 2x24 (China)': (11.64, 210.1, 228.1, 426.6, 444.0),
}


def test_irregular_panels_print_on_their_jacks():
    w = _window(); t = w.bays[0]; c = t.canvas
    for name, (first, a, b, last, total) in NEUTRIK_X.items():
        t.cmb_mod.setCurrentText(name); APP.processEvents(); t.canvas.repaint()
        n = c.ports_count; mid = n // 2
        assert [round(v, 2) for v in (c.jack_x[0], c.jack_x[mid - 1], c.jack_x[mid], c.jack_x[-1])] == [first, a, b, last], name
        # whole strip on a wide page: every inner label is centred on its jack, end labels stay on the strip
        pr, rects = _print_rects(w, QPageSize(QSizeF(520, 400), QPageSize.Millimeter, 'big'), QPageLayout.Portrait)
        mx = pr.logicalDpiX() / 25.4
        strip = [r for s, r in rects if s == Qt.DashLine][0]
        assert abs(strip.width() / mx - total) < 0.05, name
        row = sorted([r for s, r in rects if s != Qt.DashLine and abs(r.top() - strip.top()) < 1], key=lambda r: r.left())
        assert len(row) == n, name
        for i, r in enumerate(row):
            assert r.left() >= strip.left() - 0.5 and r.right() <= strip.right() + 0.5, (name, i)
            if 0 < i < n - 1: assert abs((r.center().x() - strip.left()) / mx - c.jack_x[i]) < 0.03, (name, i)
        assert all(p.right() <= q.left() + 0.5 for p, q in zip(row, row[1:])), name          # labels never overlap
        # A4: two halves, cut between the middle jacks, together exactly one strip
        pr, rects = _print_rects(w, QPageSize(QPageSize.A4), QPageLayout.Landscape); mx = pr.logicalDpiX() / 25.4
        d = [r for s, r in rects if s == Qt.DashLine]
        assert abs((d[0].width() + d[2].width()) / mx - total) < 0.05 and abs(d[0].width() / mx - (a + b) / 2) < 0.05, name
        right = sorted([r for s, r in rects if s != Qt.DashLine and abs(r.top() - d[2].top()) < 1 and r.left() >= d[2].left() - 1], key=lambda r: r.left())
        assert abs((right[0].center().x() - d[2].left()) / mx - (b - (a + b) / 2)) < 0.03, name
    w.close()


def test_irregular_panels_survive_save_and_excel():
    w = _window(); t = w.bays[0]; name = 'Neutrik NPPA-TT 2x48'
    t.cmb_mod.setCurrentText(name); want = list(t.canvas.jack_x)
    fp = os.path.abspath('irr.jackstrip'); xp = os.path.abspath('irr.xlsx')
    QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (fp, '')); QFileDialog.getOpenFileName = staticmethod(lambda *a, **k: (fp, ''))
    w.sv_p(); w.nw_p(); assert w.bays[0].canvas.jack_x is None; w.op_p()
    c = w.bays[0].canvas; assert c.jack_x == want and c.confidence == 'manufacturer' and M.derive_confidence(c, M.DEFAULT_TEMPLATES)[0] == 'manufacturer'
    QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (xp, '')); QFileDialog.getOpenFileName = staticmethod(lambda *a, **k: (xp, ''))
    w.exp_x(); w.nw_p(); w.imp_x()
    c = w.bays[0].canvas; assert c.jack_x == want and c.confidence == 'manufacturer' and c.strip_mm() == 444.0
    # a project whose position list no longer fits its port count is not trusted any more
    d = json.load(open(fp, encoding='utf-8')); d['bays'][0]['pc'] = 40; json.dump(d, open(fp, 'w', encoding='utf-8'))
    QFileDialog.getOpenFileName = staticmethod(lambda *a, **k: (fp, '')); w.op_p()
    c = w.bays[0].canvas; assert c.jack_x is None and c.confidence == 'modified'
    # switching back to a regular model drops the list
    w.bays[0].cmb_mod.setCurrentText('Neutrik / Rean RPM48 2x24'); c = w.bays[0].canvas
    assert c.jack_x is None and abs(c.jack_mm(0) - 15.0) < 0.001 and abs(c.strip_mm() - 444.0) < 0.001
    w.close()


def test_left_and_right_margin_can_differ():
    d = M.FineTuneDialog(17.0, 6.0, 18.0, 0.0, 5.0, confidence='estimated')
    d.m_spin.setValue(7.0); assert d.r_spin.value() == 7.0               # follows the left margin …
    d.r_spin.setValue(3.0); d.m_spin.setValue(8.0); assert d.r_spin.value() == 3.0      # … until it has its own value
    a = M.AddTemplateDialog(); a.name_edit.setText('X'); a.ports_spin.setValue(24); a.ts_spin.setValue(400.0)
    a.g_spin.setValue(0.0); a.m_spin.setValue(2.0); a.r_spin.setValue(9.0)
    name, t = a.get_template_data(); assert (t['side_margin'], t['right_margin'], t['total_length']) == (2.0, 9.0, 411.0)
    w = _window(); b = w.bays[0]; b.library[name] = t; b.mod_sel(name)
    pr, rects = _print_rects(w, QPageSize(QSizeF(520, 400), QPageSize.Millimeter, 'big'), QPageLayout.Portrait)
    mx = pr.logicalDpiX() / 25.4; strip = [r for s, r in rects if s == Qt.DashLine][0]
    row = sorted([r for s, r in rects if s != Qt.DashLine and abs(r.top() - strip.top()) < 1], key=lambda r: r.left())
    assert abs(strip.width() / mx - 411.0) < 0.05
    assert abs((row[0].center().x() - strip.left()) / mx - (2.0 + 400 / 48)) < 0.03
    assert abs((strip.right() - row[-1].center().x()) / mx - (9.0 + 400 / 48)) < 0.03
    del b.library[name]; w.close()


def test_paper_size_choice():
    for name, (w_mm, h_mm) in (('A4', (297, 210)), ('A3', (420, 297))):
        pr = M.make_print_printer(name)
        size = pr.pageLayout().fullRect(QPageLayout.Millimeter).size()
        assert (round(size.width()), round(size.height())) == (w_mm, h_mm), name     # always landscape
    w = _window()
    w.cmb_paper.setCurrentText('A3'); APP.processEvents()
    assert M.get_paper() == 'A3' and 'Paper A3' in w.lbl_lib.text()
    w2 = _window(); assert w2.cmb_paper.currentText() == 'A3'                        # remembered
    w2.cmb_paper.setCurrentText('A4'); assert M.get_paper() == 'A4'
    M.set_paper('Letter'); assert M.get_paper() == 'A4'                              # unknown sizes ignored
    w.close(); w2.close()


def test_a3_prints_full_19in_strip_rotated():
    import math
    from PySide6.QtCore import QPointF
    assert M.diagonal_fit(420.624, 2, 17.27, 280, 183) is None                 # A4: does not fit → halves
    ang, box = M.diagonal_fit(420.624, 2, 17.27, 403, 270)
    assert 0 < ang <= 40 and box[2] <= 403 and box[3] <= 270
    w = _window(); t = w.bays[0]
    t.cmb_mod.setCurrentText('Bittree 968 / 969 / PS96DB25F 2x48 TT 1.5RU (DS800-10)'); APP.processEvents()
    for paper, n_strips in (('A3', 2), ('A4', 4)):                             # A3: 2 whole strips, A4: 2 x 2 halves
        pr = M.make_print_printer(paper); pr.setOutputFormat(QPrinter.PdfFormat); pr.setOutputFileName(os.path.abspath('p.pdf'))
        got, orig = [], QPainter.drawRect

        def rec(self, *a):
            if a and hasattr(a[0], 'x') and self.device() is pr and self.pen().style() == Qt.DashLine:
                r, T = a[0], self.transform()
                p0, p1 = T.map(QPointF(r.left(), r.top())), T.map(QPointF(r.right(), r.top()))
                got.append(math.hypot(p1.x() - p0.x(), p1.y() - p0.y()) / (pr.logicalDpiX() / 25.4))
            return orig(self, *a)
        QPainter.drawRect = rec
        try:
            w._overflow_warned = True; w._prv_dlg = None; w.r_pr(pr)
        finally:
            QPainter.drawRect = orig
        assert len(got) == n_strips, paper
        if paper == 'A3':
            assert all(abs(L - 420.624) < 0.05 for L in got)                     # true length, not scaled
    w.close()


def test_negative_margin_end_labels_stay_on_strip():
    d = M.VERIFIED_TEMPLATES['Canford termination panel 1U 1x12 9-pin D-sub']
    assert (d['spacing'], d['side_margin'], d['label_width'], d['total_length']) == (37.5, -8.7, 20.1, 432.6)
    x = M.VERIFIED_TEMPLATES['Bittree XLR bulkhead / PS16DB25QX 1x16 1RU (DS380-10)']
    assert x['side_margin'] < 0 and '20.5' in x['source'] and 'label_width=pitch' not in x['source']
    w = _window(); t = w.bays[0]
    t.cmb_mod.setCurrentText('Canford termination panel 1U 1x12 9-pin D-sub'); APP.processEvents()
    pr, rects = _print_rects(w, QPageSize(QSizeF(520, 300), QPageSize.Millimeter, 'wide'), QPageLayout.Portrait)
    mx = pr.logicalDpiX() / 25.4
    strip = [r for s, r in rects if s == Qt.DashLine][0]
    cells = sorted([r for s, r in rects if s != Qt.DashLine and abs(r.top() - strip.top()) < 1], key=lambda r: r.left())
    assert len(cells) == 12
    assert cells[0].left() >= strip.left() - 0.5 and cells[-1].right() <= strip.right() + 0.5     # on the strip
    assert abs((cells[0].center().x() - strip.left()) / mx - 10.05) < 0.02                         # = DWG jack centre
    d2 = M.FineTuneDialog(20.1, 8.0, 37.5, 0.0, -8.7, confidence='manufacturer', source='x')
    d2.w_spin.setValue(30.0); d2.accept(); assert d2.result() != M.QDialog.Accepted                 # refused: overhang
    w.close()


def test_three_strip_panels():
    w = _window(); t = w.bays[0]
    t.cmb_mod.setCurrentText('Bittree Mini-WECo 3x32 2RU (DS430-10)'); APP.processEvents(); t.canvas.repaint(); APP.processEvents()
    c = t.canvas
    assert c.rows_count == 3 and len(c.hit_c1) == 32                      # third strip is drawn and clickable
    c.sel_c1.add(4); t.upd_txt('CAM 5 MON'); assert c.C_l1_txt[4] == 'CAM 5 MON'
    c.clear_selection(); c.sel_c1.update({0, 1}); t.mrg(); assert c.C_l1_sp[:3] == [2, 0, 1]
    pr, rects = _print_rects(w, QPageSize(QSizeF(520, 400), QPageSize.Millimeter, 'big'), QPageLayout.Portrait)
    assert len([r for s, r in rects if s == Qt.DashLine]) == 3                # three strips printed
    fp = os.path.abspath('three.jackstrip')
    QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (fp, ''))
    QFileDialog.getOpenFileName = staticmethod(lambda *a, **k: (fp, ''))
    w.sv_p(); w.op_p(); APP.processEvents()
    c = w.bays[0].canvas
    assert c.rows_count == 3 and c.C_l1_txt[0] == 'VTR-01' and c.C_l1_sp[0] == 2 and c.C_l1_txt[4] == 'CAM 5 MON'
    m = M.VERIFIED_TEMPLATES['Canford MUSA 3G HD 2U 3x16, two-way / monitoring (48-4370)']
    assert (m['rows'], m['spacing'], m['side_margin'], m['total_length']) == (3, 16.68, 82.86, 432.6)
    w.close()



def test_mosses_mitchell_templates():
    """19 layouts; first-jack distances as printed on Canford's DWG templates, strip ends symmetric."""
    mm = {n: t for n, t in M.VERIFIED_TEMPLATES.items() if n.startswith('Mosses & Mitchell')}
    assert len(mm) == 19 and len(M.VERIFIED_TEMPLATES) == 186 and len(M.PUBLIC_NAMES) == 194
    first = {'2x20': (19.05, 20.55), '2x24': (19.01, 20.51), '2x26': (19.0, 20.5), '2x32': (16.0, 17.5), '40-way': (8.37, 12.37),
             '48-way mono': (7.73, 11.73), '2x48 mono': (10.55, 14.55), '2x48 stereo': (7.58, 11.58)}
    first.update({'20-way, 8': (17.85,), '24-way, 8': (17.81,), '26-way, 8': (17.8,)})
    w = _window(); t = w.bays[0]; seen = 0
    for n in mm:
        t.cmb_mod.setCurrentText(n); APP.processEvents(); c = t.canvas
        want = next(v for k, v in first.items() if k in n)[1 if 'snap-on' in n else 0]
        assert c.panel_model == n and c.confidence == 'manufacturer' and not w.untrusted_bays()
        assert abs(c.jack_mm(0) - want) < 0.015, (n, c.jack_mm(0))
        assert abs(c.jack_mm(0) - (c.strip_mm() - c.jack_mm(c.ports_count - 1))) < 0.01, n
        seen += 1
    assert seen == 19
    s = mm['Mosses & Mitchell Bantam 2x48 stereo, centre divide, snap-on (45-249)']['jack_x']
    assert abs(s[1] - s[0] - 8.0) < 0.002 and abs(s[2] - s[1] - 9.382) < 0.002 and abs(s[24] - s[23] - 16.45) < 0.002
    w.close()



def test_v914_canford_panels():
    """38 panels with stored jack positions: fit the strip, labels don't overlap, A4 halves join, Adjust + OK changes nothing."""
    ts = {n: t for n, t in M.VERIFIED_TEMPLATES.items() if 'e.g. 4' in t['source']}
    assert len(ts) == 38
    w = _window(); tab = w.bays[0]; c = tab.canvas
    for n, t in ts.items():
        tab.cmb_mod.setCurrentText(n); APP.processEvents()
        assert c.panel_model == n and c.jack_x == t['jack_x'] and c.confidence == 'manufacturer', n
        e = [c.label_edges(i) for i in range(c.ports_count)]
        assert e[0][0] >= -0.001 and e[-1][1] <= c.strip_mm() + 0.001 and all(a[1] <= b[0] + 0.006 for a, b in zip(e, e[1:])), n
        assert abs(sum(e[0]) / 2 - c.jack_mm(0)) < 0.01 and abs(sum(e[-1]) / 2 - c.jack_mm(c.ports_count - 1)) < 0.01, n
        m = c.ports_count // 2; a, b = c.part_mm(0, m)[1], c.part_mm(m, c.ports_count)[1]
        assert abs(a + b - c.strip_mm()) < 0.01 and max(a, b) < 280, n          # fits A4 landscape
        d = M.FineTuneDialog(c.label_width, c.label_height, c.spacing, c.center_gap, c.side_margin, w, confidence=c.confidence,
                             source=c.conf_source, right_margin=c.right_margin, jack_x=c.jack_x, total=c.total_length)
        assert not d.changed() and d.result_confidence()[0] == 'manufacturer', n
        assert all(abs(x - y) < 0.006 for x, y in zip(d.get_values(), (c.label_width, c.label_height, c.spacing, c.center_gap, c.side_margin))), n
    j = ts['Canford RJ45 PRO patch panel 1x16 (45-3444)']['jack_x']; assert abs(j[8] - j[7] - 98.6) < 0.002 and abs(j[1] - j[0] - 17.4) < 0.002
    tab.cmb_mod.setCurrentText('Canford tailboard panel 2U 4-way (47-8586)')
    pr, rects = _print_rects(w, QPageSize(QSizeF(520, 400), QPageSize.Millimeter, 'big'), QPageLayout.Portrait)
    s = [r for st, r in rects if st == Qt.DashLine][0]; assert abs(s.width() / (pr.logicalDpiX() / 25.4) - 432.6) < 0.1
    w.close()



def test_v916_avp_catalogue_and_argosy():
    """34 panels: labels stay on the strip, both ends equal, first jack as printed, A4 halves fit, Adjust + OK changes nothing."""
    ts = {n: t for n, t in M.VERIFIED_TEMPLATES.items() if 'AMS25' in t['source'] or n.startswith('Argosy')}
    assert len(ts) == 34
    first = {'(AV-D232E2)': 25.4, '(AV-D234E1)': 12.7, '(AV-K248E2)': 19.304, '(AP-A226E1)': 17.475, '(AP-B248S2)': 7.95, '(AM/AU-B248S1)': 19.075,
             '(JR-32)': 11.91, '(WK-U112E1)': 15.09, '(WK-U116E1)': 13.41, '1x16, 434': 14.5, '1x20, 434': 11.0, '(100540)': 10.0, '(103944)': 14.4}
    w = _window(); tab = w.bays[0]; c = tab.canvas; seen = set()
    for n, t in ts.items():
        tab.cmb_mod.setCurrentText(n); APP.processEvents()
        assert c.panel_model == n and c.confidence == 'manufacturer' and not w.untrusted_bays(), n
        e = [c.label_edges(i) for i in range(c.ports_count)]
        assert e[0][0] >= -0.05 and e[-1][1] <= c.strip_mm() + 0.05 and all(a[1] <= b[0] + 0.006 for a, b in zip(e, e[1:])), n
        assert abs(c.jack_mm(0) - (c.strip_mm() - c.jack_mm(c.ports_count - 1))) < 0.02, n
        for k, v in first.items():
            if k in n: assert abs(c.jack_mm(0) - v) < 0.1, (n, c.jack_mm(0)); seen.add(k)
        m = c.ports_count // 2; assert max(c.part_mm(0, m)[1], c.part_mm(m, c.ports_count)[1]) < 280, n
        d = M.FineTuneDialog(c.label_width, c.label_height, c.spacing, c.center_gap, c.side_margin, w, confidence=c.confidence,
                             source=c.conf_source, right_margin=c.right_margin, jack_x=c.jack_x, total=c.total_length)
        assert not d.changed() and d.result_confidence()[0] == 'manufacturer', n
        assert d.get_values() == (c.label_width, c.label_height, c.spacing, c.center_gap, c.side_margin), n
    assert seen == set(first)
    d = M.FineTuneDialog(15.875, 6.65, 15.875, 0.0, 31.75, w, confidence='manufacturer', source='x', right_margin=31.75)
    assert not d.changed(); d.p_spin.setValue(15.9); assert d.changed() and d.get_values()[2] == 15.9 and d.get_values()[0] == 15.875
    s = ts['AVP Bantam 2x48 stereo-spaced 1RU (AP-B248S1)']['jack_x']
    assert abs(s[1] - s[0] - 7.925) < 0.002 and abs(s[2] - s[0] - 17.323) < 0.002
    f = lambda q: M.find_panels(q, dict(M.DEFAULT_TEMPLATES))[0][0]
    assert f('JR-48N') == 'AVP Datapatch RS422 2x24 2RU (JR-48)' and '(100540)' in f('100540') and 'AM/AU-B248S1)' in f('AU-B248S1')
    w.close()


def test_v916_commscope_and_switchcraft():
    w = _window(); tab = w.bays[0]; c = tab.canvas
    for n, conf, ports, first, pitch in (('Hubbell HP / HPJ series RJ45 panel, 6-port label (HPLBL4800 / HPJLBL4800)', 'manufacturer', 6, 7.94, 15.875),
                                         ('CommScope M2400 / M4800 modular panel, 6-port label', 'manufacturer', 6, 8.97, 18.98),
                                         ('CommScope SYSTIMAX 360 MFTP / HFTP shielded panel, 6-port label', 'manufacturer', 6, 7.5, 17.27),
                                         ('Switchcraft TT EZ NORM 2x48 1.5RU (strip kit DS368 / DS372)', 'measured', 48, 6.22, 8.636),
                                         ('Switchcraft TT EZ NORM 2x48 2RU (strip kit DS371 / DS373)', 'measured', 48, 6.22, 8.636)):
        tab.cmb_mod.setCurrentText(n); APP.processEvents()
        assert c.panel_model == n and c.confidence == conf and c.ports_count == ports, n
        x = [c.jack_mm(i) for i in range(ports)]
        assert abs(x[0] - first) < 0.01 and abs(x[2] - x[1] - pitch) < 0.01 and abs(x[0] - (c.strip_mm() - x[-1])) < 0.05, (n, x[:3])
        e = [c.label_edges(i) for i in range(ports)]
        assert e[0][0] >= 0 and e[-1][1] <= c.strip_mm() + 0.001 and all(a[1] <= b[0] + 0.006 for a, b in zip(e, e[1:])), n
    assert abs(x[24] - x[23] - (0.34 + 0.29) * 25.4) < 0.01
    w.close()


def test_v916_bittree_drawings():
    """First-jack distance and middle gap as measured in Bittree's panel DWG files; labels stay on the strip; A4 halves join."""
    want = {'968 / PS96DB25i 2x48 TT 1RU': (.295, .560), '968 2x48 TT stereo-spaced 2RU': (.216, .500), '488 long-frame': (1.0925, .625),
            'WECO 2x12 1RU': (1.375, 1.25), 'WECO 3x24': (1.2625, .625), 'Micro-Video 2x48 1RU': (.225, .35), '12G+ Micro-Video 2x48': (.488, .514),
            '12G+ Micro-Video 2x32': (.514, .512), 'BNC / F bulkhead 1x16': (.781, 1.0), 'bulkhead 1x24': (.62, .72), 'DIN 1.0/2.3': (.2075, .355),
            'F connector bulkhead 1x12': (1.406, 1.25), 'Mini-WECo 2x32 1RU': (.2975, .515),
            'Mini-WECo 3x32': (.4675, .515), 'Keystone 1x24': (.4, .7), 'XLR bulkhead': (.406, 1.05), 'CAP0271': (.2909, .49), 'B24 ARTIST': (.11, .71)}
    ts = {n: v for n, v in M.VERIFIED_TEMPLATES.items() if n.startswith('Bittree')}
    assert len(ts) == 34 and sum('checked against' in v['source'] for v in ts.values()) == 9
    w = _window(); tab = w.bays[0]; c = tab.canvas; seen = set()
    for n in ts:
        tab.cmb_mod.setCurrentText(n); APP.processEvents(); N = c.ports_count; x = [c.jack_mm(i) for i in range(N)]
        assert c.panel_model == n and c.confidence == 'manufacturer', n
        for k, (first, mid) in want.items():
            if k in n: assert abs(x[0] - first * 25.4) < 0.03 and abs(x[N // 2] - x[N // 2 - 1] - mid * 25.4) < 0.02, (n, x[0], x[N // 2] - x[N // 2 - 1]); seen.add(k)
        e = [c.label_edges(i) for i in range(N)]
        assert e[0][0] >= -0.05 and e[-1][1] <= c.strip_mm() + 0.05 and all(a[1] <= b[0] + 0.006 for a, b in zip(e, e[1:])), n
        if c.jack_x: assert abs(c.part_mm(0, N // 2)[1] + c.part_mm(N // 2, N)[1] - c.strip_mm()) < 0.01, n
        d = M.FineTuneDialog(c.label_width, c.label_height, c.spacing, c.center_gap, c.side_margin, w, confidence=c.confidence,
                             source=c.conf_source, right_margin=c.right_margin, jack_x=c.jack_x, total=c.total_length)
        assert not d.changed(), n
    assert seen == set(want)
    w.close()


def test_add_panel_dialog():
    """OK stays on a small screen; missing, built-in and wrong entries are refused; the new panel can be used at once."""
    from PySide6.QtWidgets import QDialogButtonBox
    w = _window(); msgs = []; old_w, old_q = QMessageBox.warning, QMessageBox.question
    QMessageBox.warning = staticmethod(lambda p, title, *a: msgs.append(title)); ans = [QMessageBox.Yes]
    QMessageBox.question = staticmethod(lambda p, title, *a: (msgs.append(title), ans[0])[1])
    try:
        for d in (M.AddTemplateDialog(w, w.library), M.FineTuneDialog(8.5, 8.0, 8.5, 0.0, 5.0, w)):
            assert d.width() >= 460 and d.height() <= d.screen().availableGeometry().height()
            d.resize(d.width(), 420); d.show(); APP.processEvents()                      # what a 1080p screen at 200 % leaves
            ok = d.findChild(QDialogButtonBox).button(QDialogButtonBox.Ok)
            assert d._body.width() >= d._body.sizeHint().width()                         # nothing cut off on the right
            assert ok.isVisible() and ok.mapTo(d, ok.rect().bottomRight()).y() < d.height(); d.close()
        d = M.AddTemplateDialog(w, w.library); d.src_edit.setText('caliper')
        d._check(); d.name_edit.setText('  '); d._check()
        d.name_edit.setText('AVP Datapatch RS422 2x24 2RU (JR-48)'); d._check()
        d.name_edit.setText('Shop panel'); d.w_spin.setValue(9.0); d._check()             # wider than the 8.5 mm pitch
        d.w_spin.setValue(8.4); d.m_spin.setValue(-3.0); d._check()
        assert msgs == ['Model name missing'] * 2 + ['Name already used', 'Labels overlap', 'End labels off the strip'] and d.result() != M.QDialog.Accepted
        d.m_spin.setValue(5.0); d._check(); assert d.result() == M.QDialog.Accepted
        w.library['Shop panel'] = d.get_template_data()[1]; ans[0] = QMessageBox.No
        d2 = M.AddTemplateDialog(w, w.library); d2.src_edit.setText('x'); d2.name_edit.setText('Shop panel'); d2._check()
        assert msgs[-1] == 'Replace panel?' and d2.result() != M.QDialog.Accepted
        del w.library['Shop panel']; ans[0] = QMessageBox.Yes; c = w.bays[0].canvas; c.A_l1_txt[0] = 'KEEP'

        def fill(dlg):
            dlg.name_edit.setText('Shop panel'); dlg.src_edit.setText('caliper'); dlg.ports_spin.setValue(24); dlg.ts_spin.setValue(381.0); dlg.w_spin.setValue(15.875)
            dlg._check(); return dlg.result()
        old = M.AddTemplateDialog.exec; M.AddTemplateDialog.exec = fill
        try: w.add_tmpl()
        finally: M.AddTemplateDialog.exec = old
        assert msgs[-1] == 'Panel saved' and c.panel_model == 'Shop panel' and c.ports_count == 24 and c.spacing == 15.875 and c.A_l1_txt[0] == 'KEEP'
        assert w.bays[0].cmb_mod.currentText() == 'Shop panel' and 'Shop panel' in M.load_library()
        del w.library['Shop panel']; M.save_library(w.library)
    finally:
        QMessageBox.warning, QMessageBox.question = old_w, old_q
    w.close()


def test_find_panel():
    """Product codes point at existing templates; search ranks exact codes first; using a code sets the product's rows."""
    ix = M.PRODUCT_INDEX; lib = dict(M.DEFAULT_TEMPLATES)
    assert len({c for c, _, _ in ix}) == 1906 and all(n in lib for _, n, _ in ix) and len(set(ix)) == len(ix)
    assert all(rows is None or 1 <= rows <= 6 for _, _, rows in ix)
    f = lambda q: M.find_panels(q, lib)
    bt = {c: n for c, n, _ in ix if n.startswith('Bittree')}
    assert len(bt) == 955 and set(bt.values()) == {n for n in lib if n.startswith('Bittree')} and not any(ch in c for c in bt for ch in '{}')
    assert M._braces('a{b,c{1,2}}d{,x}') == ['abd', 'abdx', 'ac1d', 'ac1dx', 'ac2d', 'ac2dx']
    for q, n in (('B96DC-FNIBS/E3 M2OU12B', '968 / PS96DB25i'), ('b96dcnnsste3m2ou7b', '969 2x48 TT 2RU'), ('B96DC-HNRSH/ID S2OU7B', '968 2x48 TT stereo-spaced 1.5RU'),
                 ('B64T-AV75', 'Mini-WECo 2x32 1.5RU'), ('B48DC-FNPLT/E90 M2OU7L', '489 long-frame 2x24 2RU'), ('B24E3ARTIST/D', 'B24 ARTIST'), ('DSGIGE124D', 'DSGIGE124D')):
        assert f(q)[0][0].startswith('Bittree ' + n), q
    assert len({n for n, _, _ in f('B96DC')[:7]}) == 7                                    # a short code shows every model first
    bnc = 'Canford BNC / DIN 1.0/2.3 / Micro BNC panel 16-way, 27.53 mm (48-4741)'
    for q in ('48-4741', '484741', ' 48 4741 '): assert f(q)[0] == (bnc, '48-4741', 2), q
    assert f('AV-C224E1')[0][0] == 'AVP WECO / longframe 2x24 1RU (E1)'                  # exact before AV-C224E15
    assert {n for n, c, _ in f('46-3587') if c == '46-3587'} == {'Canford opticalCON / fibre panel 16-way, 26.5 mm (46-3482)',
                                                                 'Canford fibre panel SC simplex 16-way (46-3587)'}
    assert all('RJ45' in n for n, _, _ in f('rj45')) and f('M&M bantam') and f('zzz') == [] and len(f('')) == 60
    lib['My own XLR box'] = dict(BANTAM); assert f('own xlr')[0][0] == 'My own XLR box'
    w = _window(); t = w.bays[0]; c = t.canvas; c.A_l1_txt[0] = 'KEEP'
    d = M.FindPanelDialog(w.library, t); d.edit.setText('48-4764'); d.accept(); assert d.result_item[2] == 4 and 'second bay' in d.info.text()
    t.use_panel(*d.result_item); assert c.ports_count == 12 and c.rows_count == 3 and c.confidence == 'manufacturer' and c.A_l1_txt[0] == 'KEEP'
    assert t.cmb_mod.currentText() == c.panel_model
    t.use_panel(bnc, '48-3772', 1); assert c.rows_count == 1
    t.use_panel(bnc); assert c.rows_count == 2                                            # without a code: the template's own rows
    d.edit.setText('zzz'); d.result_item = None; d.accept(); assert d.result_item is None
    w.close()


def test_editions():
    """GitHub edition carries no private panel; the local edition adds them, protected, and never loses them on save."""
    import importlib.util
    import subprocess
    assert M.LOCAL_TEMPLATES == {} and M.VERSION_TEXT == M.APP_VERSION and set(M.DEFAULT_TEMPLATES) == M.PUBLIC_NAMES
    spec_txt = (ROOT / 'JackStrip.spec').read_text(encoding='utf-8')
    assert "if LOCAL:" in spec_txt and 'set JACKSTRIP_LOCAL=\n' in (ROOT / 'build_exe.bat').read_text(encoding='utf-8')
    if (ROOT / '.git').exists():
        try: ls = subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True, text=True).stdout
        except OSError: ls = ''
        assert 'local_templates' not in ls and '.enc' not in ls and '.jackstrip' not in ls
    fp = os.path.abspath('local_templates.json')
    pub = next(iter(M.PUBLIC_NAMES))
    json.dump({'My private 2x48': dict(BANTAM), pub: dict(BANTAM), 'broken': 5}, open(fp, 'w'))
    os.environ['JACKSTRIP_LOCAL'] = fp
    try:
        sp = importlib.util.spec_from_file_location('main_local', ROOT / 'main.py'); L = importlib.util.module_from_spec(sp); sp.loader.exec_module(L)
    finally: os.environ.pop('JACKSTRIP_LOCAL')
    assert set(L.LOCAL_TEMPLATES) == {'My private 2x48'} and L.VERSION_TEXT.endswith('LOCAL')
    assert L.DEFAULT_TEMPLATES[pub] == M.DEFAULT_TEMPLATES[pub]            # a private file cannot change a named panel
    d = tempfile.mkdtemp(); L.app_dir = lambda: d; L._user_data_dir = lambda: d
    w = L.JackStripApp()
    assert 'LOCAL' in w.windowTitle() and w.bays[0].cmb_mod.currentText() == 'My private 2x48' and w.bays[0].canvas.spacing == 7.94
    p = L.save_library(w.library); assert set(L.decrypt_data(open(p, encoding='utf-8').read())) == {'My private 2x48'}
    w.close()


if __name__ == '__main__':
    tests = [v for k, v in sorted(globals().items()) if k.startswith('test_') and callable(v)]
    for fn in tests:
        fn(); print('PASS', fn.__name__)
    print(f'{len(tests)} tests passed')


def _key(widget, seq):
    from PySide6.QtTest import QTest
    k = M.QKeySequence(seq)[0]; QTest.keyClick(widget, k.key(), k.keyboardModifiers()); APP.processEvents()


def test_undo_redo():
    """Every kind of edit can be undone and redone; typing in one label is one step; removed bays come back with their texts."""
    w = _window(); w.show(); t = w.bays[0]; c = t.canvas; APP.processEvents()
    assert not w.b_undo.isEnabled() and not w.b_redo.isEnabled()
    c.sel['a1'].add(3); t.sync_toolbar(); old = c.A_l1_txt[3]
    for s in ('C', 'CA', 'CAM'): t.edit_txt.setText(s)
    assert len(w._hist) == 2 and c.A_l1_txt[3] == 'CAM'
    t.app_b(); assert len(w._hist) == 2 or c.A_l1_bd[3] is not True                      # same value again = no step
    c.sel['a1'].add(4); t.mrg(); assert c.A_l1_sp[3] == 2 and w._pos == 2
    t.app_md(1); assert c.A_mod[3] == 1 and w._pos == 3
    model, n = c.panel_model, c.ports_count; t.cmb_mod.setCurrentText('Bittree WECO 2x12 1RU (DS250-10)'); assert c.ports_count == 12 and w._pos == 4
    _key(t.edit_txt, 'Ctrl+Z'); assert (c.panel_model, c.ports_count, t.cmb_mod.currentText()) == (model, n, model)     # also from inside the text field
    w.undo(); assert c.A_mod[3] == 2 and c.A_l1_sp[3] == 2
    w.undo(); assert c.A_l1_sp[3:5] == [1, 1] and c.A_l1_txt[3] == 'CAM'
    w.undo(); assert c.A_l1_txt[3] == old and not w.b_undo.isEnabled(); w.undo()
    for _ in range(9): w.redo()
    assert c.ports_count == 12 and c.A_mod[3] == 1 and not w.b_redo.isEnabled()
    w.sp_b.setValue(3); w.bays[2].canvas.sel['a1'].add(0); w.bays[2].sync_toolbar(); w.bays[2].edit_txt.setText('LAST BAY'); w.sp_b.setValue(1)
    w.undo(); assert len(w.bays) == 3 == w.sp_b.value() and w.bays[2].canvas.A_l1_txt[0] == 'LAST BAY'
    w.undo(); w.bays[0].canvas.sel['a1'].add(0); w.bays[0].sync_toolbar(); w.bays[0].edit_txt.setText('NEW BRANCH'); assert not w.b_redo.isEnabled()
    c.sel['a1'].clear()
    for i in range(260): c.A_l1_txt[0] = str(i); w.checkpoint()
    assert len(w._hist) == w.UNDO_STEPS + 1
    q = QMessageBox.question; QMessageBox.question = staticmethod(lambda *a, **k: QMessageBox.Discard)
    try: w.nw_p(); assert not w.b_undo.isEnabled() and len(w._hist) == 1
    finally: QMessageBox.question = q
    w.close()


def test_zoom():
    """Zoom changes only the view: labels are hit where they are drawn, positions in mm stay the same."""
    from PySide6.QtTest import QTest
    w = _window(); w.resize(1440, 900); w.show(); t = w.bays[0]; c = t.canvas; APP.processEvents()
    t.cmb_mod.setCurrentText('Bittree 968 / PS96DB25i 2x48 TT 1RU (DS250-10)'); APP.processEvents()
    v = t.view; assert c.width() == v.viewport().width() and not v.horizontalScrollBar().isVisible()
    mm = [c.jack_mm(i) for i in range(48)]; seen = []
    for z in (100, 200, 400):
        v.set_zoom(z); APP.processEvents(); c.repaint()
        assert c.width() == int(v.viewport().width() * z / 100) and [c.jack_mm(i) for i in range(48)] == mm
        r = c.hit['b1'][47]; p = (r.center() * c.zoom).toPoint(); QTest.mouseClick(c, M.Qt.LeftButton, M.Qt.NoModifier, p); assert c.sel['b1'] == {47}
        seen.append(r.width())
    assert max(seen) - min(seen) < 0.5 and not t.b_z['in'].isEnabled() and t.b_z['fit'].text() == '400 %'
    v.set_zoom(100); v.set_zoom(300); APP.processEvents(); x = c.hit['b1'][47].center().x() * 3 - v.horizontalScrollBar().value()
    assert 0 < x < v.viewport().width()                                                  # zooming follows the selected label
    t.cmb_mod.setCurrentText('Bittree Mini-WECo 3x32 2RU (DS430-10)'); APP.processEvents(); c.repaint(); assert c.hit['c2'][0].bottom() * 3 < c.height()
    for width in (1100, 1368, 1440, 1900):                                               # the buttons of the top bar are never cut off
        w.resize(width, 800); APP.processEvents(); assert all(b.width() >= b.minimumSizeHint().width() for b in w._bar), width
    assert all(b.text() == s for b, s in w._bar.items())
    _key(w, 'Ctrl+0'); assert c.zoom == 1.0 and c.width() == v.viewport().width()
    w.close()


def test_wiring_schedule(tmp_path):
    """Wiring data: merged labels, direction, numbering, project file, Excel round trip and the formatted schedule."""
    from openpyxl import load_workbook
    w = _window(); w.sp_b.setValue(2); t = w.bays[0]; c = t.canvas
    t.cmb_mod.setCurrentText('Bittree WECO 2x12 1RU (DS250-10)'); w.bays[1].cmb_mod.setCurrentText('CommScope M2400 / M4800 modular panel, 6-port label')
    c.sel['a1'].update((0, 1)); t.mrg(); c.A_l1_txt[0] = 'CAM 1'; c.A_l2_txt[:3] = ['PGM', '=CLEAN', 'ISO']; c.A_mod[2] = 1; w.checkpoint()
    d = M.WiringDialog(w); x = {n: i for i, n in enumerate(d.COLS)}; assert d.tb.rowCount() == 24
    assert [d.tb.item(1, x[k]).text() for k in ('Jack', 'Group', 'Label', 'Direction', 'Paired jack')] == ['PB-01-A02', 'CAM 1', '=CLEAN', 'Source', 'PB-01-B02']
    assert d.tb.item(2, x['Label']).text() == '' and d.tb.item(12, x['Direction']).text() == 'Destination'      # one-line label; row B
    d.tb.item(1, x['Cable no.']).setText(' v002 '); d.pre.setText('V'); d.tb.clearSelection(); d.number()
    assert [d.tb.item(i, x['Cable no.']).text() for i in range(4)] == ['V001', 'v002', 'V003', 'V004']
    d.tb.item(5, x['Cable no.']).setText('V001'); assert 'used more than once' in d.info.text()
    M.QApplication.clipboard().setText('HD-SDI\t\tCCU 1 OUT\r\nAES\t\tDESK\r\n'); d.tb.setCurrentCell(0, x['Signal']); _key(d.tb, 'Ctrl+V')
    assert d.tb.item(0, x['Device / connector']).text() == 'CCU 1 OUT' and d.tb.item(1, x['Signal']).text() == 'AES'      # an empty cell in the clipboard clears the cable number, as in Excel
    d.store(); w.checkpoint(); assert c.A_w_dev[:2] == ['CCU 1 OUT', 'DESK'] and c.A_w_sig[0] == 'HD-SDI'
    pos = w._pos; w.undo(); assert c.A_w_dev[0] == ''; w.redo(); assert c.A_w_dev[0] == 'CCU 1 OUT' and w._pos == pos
    rows = M.wiring_rows([b.canvas for b in w.bays]); assert len(rows) == 30 and rows[-1]['Direction'] == '' == rows[-1]['Paired jack']
    M.write_wiring(tmp_path / 'w.xlsx', rows, 'A3'); ws = load_workbook(tmp_path / 'w.xlsx').active
    hd = [k.value for k in ws[1]]; r2, r3, r14 = ({h: k.value for h, k in zip(hd, ws[n])} for n in (2, 3, 14))
    assert (r2['From'], r2['To'], r2['Group']) == ('CCU 1 OUT', 'PB-01-A01', 'CAM 1') and r3['Label'] == '=CLEAN' and ws['F3'].data_type == 's'
    assert r14['From'] == 'PB-01-B01' and ws.max_row == 31 and ws.freeze_panes == 'A2' and ws.auto_filter.ref == 'A1:M31' and ws.page_setup.paperSize in (8, '8')
    q, i_, s_, o_ = QMessageBox.question, QMessageBox.information, QFileDialog.getSaveFileName, QFileDialog.getOpenFileName
    QMessageBox.question = staticmethod(lambda *a, **k: QMessageBox.Discard); QMessageBox.information = staticmethod(lambda *a, **k: None)
    try:
        for name, save, load in (('p.jackstrip', w.sv_p, w.op_p), ('e.xlsx', w.exp_x, w.imp_x)):
            f = str(tmp_path / name); QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (f, '')); QFileDialog.getOpenFileName = staticmethod(lambda *a, **k: (f, ''))
            save(); w.reset_bays(1); w.checkpoint(); assert w.bays[0].canvas.A_w_dev[0] == ''; load(); k = w.bays[0].canvas
            assert k.A_w_dev[:2] == ['CCU 1 OUT', 'DESK'] and k.A_w_cab[1:3] == ['', 'V003'] and k.A_w_cab[95] == ''
        w.undo(); assert w.bays[0].canvas.A_w_dev[0] == ''                                # an import can be undone
    finally: QMessageBox.question, QMessageBox.information, QFileDialog.getSaveFileName, QFileDialog.getOpenFileName = q, i_, s_, o_
    w.close()


def test_project_file_and_recovery(tmp_path, monkeypatch):
    """Save keeps the file name, questions only for unsaved work, a damaged file changes nothing, a crash loses nothing."""
    monkeypatch.setattr(M, '_user_data_dir', lambda: str(tmp_path / 'data')); asked, ans = [], [QMessageBox.Discard]
    monkeypatch.setattr(QMessageBox, 'question', staticmethod(lambda p, title, *a, **k: (asked.append(title), ans[0])[1])); names = [str(tmp_path / 'one.jackstrip')]; dlg = []
    monkeypatch.setattr(QFileDialog, 'getSaveFileName', staticmethod(lambda *a, **k: (dlg.append(1), (names[0], ''))[1]))
    w = _window(); t = w.bays[0]; assert not w.is_dirty() and w.sv_p() and w.path == names[0] and len(dlg) == 1
    t.select('a1', 0); t.edit_txt.setText('SAVED'); assert w.is_dirty() and 'one.jackstrip *' in w.windowTitle()
    assert w.sv_p() and len(dlg) == 1 and not w.is_dirty() and '*' not in w.windowTitle() and json.load(open(names[0], encoding='utf-8'))['bays'][0]['A1_txt'][0] == 'SAVED'
    t.edit_txt.setText('X'); w.undo(); assert not w.is_dirty()                            # back at the saved state
    bad = tmp_path / 'bad.jackstrip'; bad.write_text('{"bays": [{"pc": 4, "A_md": 5}, 7]}', encoding='utf-8'); w.sp_b.setValue(2); w.bays[1].canvas.A_l1_txt[0] = 'KEEP ME'; w.checkpoint()
    w.op_p(str(bad)); assert len(w.bays) == 2 and w.bays[1].canvas.A_l1_txt[0] == 'KEEP ME' and w.path == names[0]
    names[0] = str(tmp_path / 'no_folder' / 'x.jackstrip'); old = open(w.path, encoding='utf-8').read()
    assert w.sv_as() is False and w.path.endswith('one.jackstrip') and w.is_dirty() and open(w.path, encoding='utf-8').read() == old
    asked.clear(); w.bays[0].canvas.A_l1_txt[0] = 'UNSAVED'; w.checkpoint(); w.autosave(); rec = Path(w._rec); assert rec.exists()
    w2 = _window(); w2.offer_recovery(); assert not asked                                # the other program is still running
    w._lock.unlock(); ans[0] = QMessageBox.Yes; w2.offer_recovery(); assert asked == ['Recover unsaved work']
    assert w2.bays[0].canvas.A_l1_txt[0] == 'UNSAVED' and w2.path == w.path and w2.is_dirty() and not rec.exists() and Path(w2._rec).exists()
    assert w2.sv_p() and not list((tmp_path / 'data' / 'Recovery').glob('*.jackstrip')) and w2.recent()[0] == w2.path
    asked.clear(); w2.close(); assert not asked; w._lock = None; ans[0] = QMessageBox.Discard; w.close(); assert asked == ['Confirm Exit']


def test_fast_label_entry():
    """Enter and arrows, range selection, series, list and paste from Excel, all aware of merged and one-line labels."""
    from PySide6.QtTest import QTest
    w = _window(); t = w.bays[0]; c = t.canvas; t.cmb_mod.setCurrentText('Bittree WECO 2x12 1RU (DS250-10)'); APP.processEvents(); c.repaint(); clip = QApplication.clipboard()
    c.sel['a1'].update((2, 3)); t.mrg(); c.A_mod[5] = 1; t.select('a1', 1)
    at = lambda: t.first_selected()
    _key(t.edit_txt, 'Return'); assert at() == ('a1', 2) and t.edit_txt.hasSelectedText(); _key(t.edit_txt, 'Return'); assert at() == ('a1', 4)
    _key(t.edit_txt, 'Shift+Return'); assert at() == ('a1', 2); _key(t.edit_txt, 'Down'); assert at() == ('a2', 2); _key(t.edit_txt, 'Down'); assert at() == ('b1', 2)
    t.select('a1', 5); _key(t.edit_txt, 'Down'); assert at() == ('b1', 5)                 # J06 has no second line
    t.select('a1', 11); t.move(1); assert at() == ('b1', 0); t.move(-1); assert at() == ('a1', 11)
    def click(k, i, m): QTest.mouseClick(c, Qt.LeftButton, m, c.hit[k][i].center().toPoint())
    click('a1', 1, Qt.NoModifier); click('a1', 6, Qt.ShiftModifier); assert c.sel['a1'] == {1, 2, 4, 5, 6}; click('a1', 4, Qt.ControlModifier); assert c.sel['a1'] == {1, 2, 5, 6}
    t.select('a1', 0); d = M.FillDialog(t.targets(), t); assert len(d.targets) == 11; d.pat.setText('CAM ##'); d.rep.setValue(2); d.count.setValue(6)
    assert d.texts() == ['CAM 01', 'CAM 01', 'CAM 02', 'CAM 02', 'CAM 03', 'CAM 03']; n = w._pos; t.set_texts(d.pairs()); assert w._pos == n + 1
    assert [c.A_l1_txt[i] for i in (0, 1, 2, 4, 5, 6)] == d.texts() and c.A_l1_txt[7] == 'VTR-08'
    d.lst.setPlainText('ENG\nPROD\n'); assert d.r_list.isChecked() and d.texts() == ['ENG', 'PROD']; d.lst.setPlainText(''); assert not d.b_ok.isEnabled()
    assert [M.series_text(p, 7) for p in ('VTR', 'IN ###', 'A#-B#')] == ['VTR 7', 'IN 007', 'A7-B7']
    clip.setText('MIC 1\r\nMIC 2\r\nMIC 3\r\n'); t.select('b1', 9); _key(t.edit_txt, 'Ctrl+V'); assert c.B_l1_txt[9:12] == ['MIC 1', 'MIC 2', 'MIC 3']      # Excel column
    clip.setText('G1\tG2\tG3\r\nL\tR\tM\r\n'); t.select('b1', 0); _key(t.edit_txt, 'Ctrl+V'); assert c.B_l1_txt[:3] == ['G1', 'G2', 'G3'] and c.B_l2_txt[:3] == ['L', 'R', 'M']
    clip.setText('ONE CELL\r\n'); t.select('b1', 4); _key(t.edit_txt, 'Ctrl+V'); assert c.B_l1_txt[4] == 'ONE CELL'
    MSGS.clear(); clip.setText('\n'.join('ABCDE')); t.select('b1', 9); _key(t.edit_txt, 'Ctrl+V'); assert c.B_l1_txt[9:12] == ['A', 'B', 'C'] and '2 more' in str(MSGS)
    t.select('a1', 0); _key(t.edit_txt, 'Ctrl+A'); assert len(c.sel['a1']) == 11; t.edit_txt.deselect(); _key(t.edit_txt, 'Ctrl+C')
    assert clip.text().split('\t')[:4] == ['CAM 01', 'CAM 01', 'CAM 02', 'CAM 02']; t.select('b1', 0); _key(t.edit_txt, 'Ctrl+V'); assert c.B_l1_txt[:4] == ['CAM 01', 'CAM 01', 'CAM 02', 'CAM 02']
    t.select('a1', 0); t.edit_txt.setText('PLAIN'); t.edit_txt.selectAll(); _key(t.edit_txt, 'Ctrl+C'); assert clip.text() == 'PLAIN'                     # normal copy still works
    w.close()


def _ui(w, key, value):
    n = w.set_ui(key, value); APP.processEvents(); return n


def test_translations_complete():
    """Every interface text has an Arabic translation with the same placeholders and line breaks."""
    import ast, re
    keys = set()
    def texts(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, str): keys.add(n.value)
        elif isinstance(n, ast.IfExp): texts(n.body); texts(n.orelse)
    for n in ast.walk(ast.parse((Path(M.__file__)).read_text(encoding='utf-8'))):
        if isinstance(n, ast.Call) and getattr(n.func, 'id', '') == 'T' and n.args: texts(n.args[0])
    keys |= {v[1] for v in M.CONF_LEVELS.values()} | set(M.THEMES.values()) | set(M.WiringDialog.COLS) | {t.get('category', 'Audio') for t in M.DEFAULT_TEMPLATES.values()} | {M.MARGIN_TIP}
    ar = M.TRANSLATIONS['ar']; slots = lambda s: sorted(re.findall(r'\{\d[^}]*\}', s))
    assert not keys - set(ar), keys - set(ar)
    assert not [k for k in ar if slots(k) != slots(ar[k]) or k.count('\n') != ar[k].count('\n')]


def test_language_and_theme(tmp_path):
    """Switching keeps the project, its undo history and the file; print and Excel output are the same in every language and theme."""
    w = _window(); t = w.bays[0]; t.cmb_mod.setCurrentText('Bittree WECO 2x12 1RU (DS250-10)'); w.sp_b.setValue(2); t.select('a1', 0); t.edit_txt.setText('كاميرا 1'); w.path = 'x.jackstrip'
    def output(win):
        pr = QPrinter(QPrinter.HighResolution); pr.setOutputFormat(QPrinter.PdfFormat); f = tmp_path / f'{M.LANG}_{M.THEME}.pdf'; pr.setOutputFileName(str(f)); pr.setResolution(150)
        pr.setPageSize(QPageSize(QPageSize.A4)); pr.setPageOrientation(QPageLayout.Landscape); win.r_pr(pr)
        import re, zlib
        raw = f.read_bytes(); pages = []                                                          # drawing commands only: the file also holds its date and an id
        for x in re.finditer(rb'stream\r?\n(.*?)endstream', raw, re.S):
            try: z = zlib.decompressobj().decompress(x[1])
            except zlib.error: continue
            if b' re\n' in z or b' Tm' in z or b' cm\n' in z: pages.append(z)
        assert pages and sum(map(len, pages)) > 5000
        return pages
    base = output(w); rows = M.wiring_rows([b.canvas for b in w.bays]); steps = len(w._hist)
    try:
        for key, val in (('ui/language', 'ar'), ('ui/theme', 'light'), ('ui/language', 'en'), ('ui/theme', 'dark')):
            w = _ui(w, key, val); c = w.bays[0].canvas
            assert c.A_l1_txt[0] == 'كاميرا 1' and c.ports_count == 12 and len(w.bays) == 2 and len(w._hist) == steps and w.path == 'x.jackstrip' and w.is_dirty()
            assert output(w) == base and M.wiring_rows([b.canvas for b in w.bays]) == rows, val
            c.repaint(); assert c.hit['a1'][0].x() < c.hit['a1'][11].x() and c.layoutDirection() == Qt.LeftToRight                # J01 stays on the left
            if val == 'ar':
                assert APP.layoutDirection() == Qt.RightToLeft and 'حفظ' in ''.join(w._bar.values()) and 'بيانات المصنّع' in w.bays[0].status_text()
                w.resize(1240, 760); APP.processEvents(); assert all(b.width() >= b.minimumSizeHint().width() for b in w._bar)
                for d in (M.WiringDialog(w), M.FillDialog(w.bays[0].targets(), w), M.AddTemplateDialog(w, w.library), M.FindPanelDialog(w.library, w), M.CalibrationDialog(w)): d.show(); APP.processEvents(); d.close()
        assert w.set_ui('ui/theme', 'dark') is None and APP.layoutDirection() == Qt.LeftToRight
        w.undo(); assert w.bays[0].canvas.A_l1_txt[0] == 'VTR-01'
    finally:
        for k in ('ui/language', 'ui/theme'): M._settings().remove(k)
        M.apply_theme(APP)
    w.close()


def test_first_window_and_long_texts():
    """The window fits a full-HD screen at 125 %, long texts show their beginning, Ctrl+A marks the text for typing over it."""
    w = _window(); room = APP.primaryScreen().availableGeometry()
    assert w.minimumHeight() <= max(1, room.height() - 40) and M.JackStripApp().height() <= room.height() - 40
    t = w.bays[0]; assert t.f_cb.lineEdit().cursorPosition() == 0
    t.select('a1', 0); t.edit_txt.deselect(); t.select_row(); assert t.edit_txt.selectedText() == t.edit_txt.text() != ''
    w.close()


def test_v918_type_letters(tmp_path):
    """V / A / N / F / I / P: letter search, buttons, right category for every factory panel, old wrong category repaired on open."""
    import json
    lib = dict(M.DEFAULT_TEMPLATES); f = lambda q, **k: [n for n, _, _ in M.find_panels(q, lib, 999, **k)]
    assert {t['category'] for t in lib.values()} == {'Video', 'Audio', 'Network / Data', 'Fibre', 'Intercom'}
    assert {k: len(f(k)) for k in M.PANEL_TYPES} == {'V': 100, 'A': 74, 'N': 16, 'F': 7, 'I': 1, 'P': 0}
    assert all(M.panel_types(n, t) for n, t in lib.items())
    assert f('v 2x32') and all('2x32' in n and lib[n]['category'] == 'Video' for n in f('v 2x32')) and f('V 2x32') == f('2x32', kind='V')
    assert f('N rj45') and not f('A rj45') and f('V 48-4741')[0].endswith('(48-4741)') and not f('A 48-4741')
    assert f('F connector')[0] == 'Bittree F connector bulkhead 1x12 1RU (DS580-10)'      # a connector name, not only fibre
    assert set(f('a universal')) & set(f('v universal')) and f('AV-C224E1')[0].startswith('AVP WECO')
    w = _window(); t = w.bays[0]; d = M.FindPanelDialog(w.library, t)
    assert 'P' not in d.kinds and len(d.found) == len(w.library) and d.kinds[''].isChecked()
    d.kinds['N'].click(); assert len(d.found) == 16 and d.kinds['N'].isChecked() and not d.kinds[''].isChecked()
    d.edit.setText('V 2x32'); assert d.kinds['V'].isChecked() and not d.kinds['N'].isChecked()
    d.kinds['A'].click(); assert d.edit.text() == '2x32' and d.kinds['A'].isChecked() and d.found
    d.edit.setText('P'); assert not d.found and 'power' in d.info.text()
    a = M.AddTemplateDialog(w); assert a.cat_combo.currentData() == 'Audio' and a.cat_combo.findData('Power') >= 0
    n = 'AVP Universal bulkhead 1x12 1RU (WK-U112E1)'; t.use_panel(n); p = tmp_path / 'old.jackstrip'
    w.path = str(p); w.sv_p(); j = json.loads(p.read_text(encoding='utf-8')); assert j['bays'][0]['cat'] == 'Video'
    j['bays'][0]['cat'] = 'Canford BNC / DIN 1.0/2.3 / Micro BNC'; p.write_text(json.dumps(j), encoding='utf-8')
    w.op_p(str(p)); c = w.bays[0].canvas; assert c.category == 'Video' and c.confidence == 'manufacturer' and c.panel_model == n
    assert M.panel_category('Custom', 'My own box') == 'Custom'
    w.close()
