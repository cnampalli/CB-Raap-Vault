"""Regression test for the Attachment H intake workbook's automatic verdict.

Builds a temporary copy of the workbook with edge-case rows on "Team 01", calculates every formula with the
`formulas` engine (no Excel needed) and checks each row's verdict and tier, the HashiCorp Vault example and
the CyberArk summary counts. Run it after any change to build_intake_workbook.py.

Setup (once, in any virtual environment):  pip install openpyxl formulas
Run:                                       python docs/cyberark-psm/tools/test_intake_workbook.py
Exit code 0 = all checks pass.
"""
import importlib.util
import os
import sys
import tempfile

import formulas

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('build_intake_workbook', os.path.join(HERE, 'build_intake_workbook.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
m.TEAM_TABS = 2  # fewer blank tabs keeps the calculation fast; the formulas are identical on every tab

NS = m.NS


def row(app, accounts, access, account, login, pw, vendor='No', lic='Not needed (web or SSH)'):
    return [app, accounts, access, account, login, pw, vendor, 10, 2, 'No', 'No', lic, 'Yes', '']


# (row, expected verdict prefix, expected tier)
CASES = [
    (row('Windows Server', 'local admin', m.RDP, m.SRVLOCAL, m.PLAIN, m.PW_WIN), 'NO: built-in', 'T0'),
    (row('ThickApp', 'admin', m.APP, m.APPLOCAL, m.PLAIN, m.PW_API, lic='Yes'),
     'YES: custom connector + custom plugin', 'T2'),
    (row('WebApp', 'admin', m.WEB, m.APPLOCAL, m.PLAIN, m.PW_WEB), 'YES: custom CPM plugin', 'T1'),
    (row('WebApp2', 'admin', m.WEB, m.APPLOCAL, m.PLAIN, m.PW_WEB, vendor=m.VENDOR_YES), 'NO: built-in', 'T1'),
    (row('ThickApp2', 'admin', m.APP, m.APPLOCAL, m.PLAIN, m.PW_API, lic='No'), 'BLOCKED', 'T2'),
    (row('Unknown', 'admin', NS, m.APPLOCAL, m.PLAIN, m.PW_API), 'CHECK', '?'),
    (row('Partial', 'admin', m.WEB, m.APPLOCAL, None, m.PW_API), 'INCOMPLETE', '?'),
    (row('TokenApp', 'token', m.WEB, m.TOKEN, m.PLAIN, m.PW_NONE), 'NOT FOR PSM', 'n/a'),
    (row('SSOApp', 'admin', m.WEB, m.SSO, m.PLAIN, m.PW_WEB), 'CHECK', 'T3'),
    (row('MFAApp', 'admin', m.WEB, m.APPLOCAL, m.MFA, m.PW_NONE), 'YES: custom connector', 'T3'),
    # Known product with a Marketplace platform: the team's "No" must not cause a false custom build.
    (row('Cisco IOS / NX-OS', 'enable', m.SSH, m.APPLOCAL, m.PLAIN, m.PW_NET), 'NO: built-in', 'T0'),
    (row('Juniper SRX', 'root', m.SSH, m.APPLOCAL, m.PLAIN, m.PW_NET), 'YES: custom CPM plugin', 'T0'),
    (row('Microsoft SQL Server', 'sa', m.DBT, m.APPLOCAL, m.PLAIN, m.PW_DB, lic='Yes'), 'NO: built-in', 'T1'),
    (row('ThickExtra', 'admin', m.APP, m.AD, m.EXTRA, m.PW_AD, lic='Yes'), 'YES: custom connector', 'T3'),
]
EXAMPLE = [('NO: built-in', 'T1', 6), ('YES: custom CPM plugin', 'T1', 2), ('NO: built-in', 'T0', 6),
           ('NOT FOR PSM', 'n/a', 1)]
# Rows, YES, NO, NO build, CHECK, INCOMPLETE, BLOCKED, NOT FOR PSM (test rows + example rows)
SUMMARY = [18, 6, 6, 0, 2, 1, 1, 2]


def main():
    tmp = tempfile.mkdtemp()
    path = os.path.join(tmp, 'intake_test.xlsx')
    m.build(path, test_rows=[c[0] for c in CASES])
    sol = formulas.ExcelModel().loads(path).finish().calculate()

    def val(sheet, cell):
        v = sol[f"'[intake_test.xlsx]{sheet.upper()}'!{cell}"].value
        return v[0][0] if hasattr(v, '__len__') else v

    fails = 0

    def check(ok, label, detail):
        nonlocal fails
        fails += not ok
        print('PASS' if ok else 'FAIL', label, '|', detail)

    v, t, tot = m.COL['verdict'], m.COL['tier'], m.COL['total']
    for i, (r, exp_v, exp_t) in enumerate(CASES):
        got_v, got_t = str(val('Team 01', f'{v}{m.FIRST + i}')), str(val('Team 01', f'{t}{m.FIRST + i}'))
        check(got_v.startswith(exp_v) and got_t == exp_t, f'{r[0]:22}', f'{got_v} | {got_t}')
    for i, (exp_v, exp_t, exp_total) in enumerate(EXAMPLE):
        cell = m.FIRST + i
        got_v, got_t = str(val(m.EXAMPLE_TAB, f'{v}{cell}')), str(val(m.EXAMPLE_TAB, f'{t}{cell}'))
        got_total = val(m.EXAMPLE_TAB, f'{tot}{cell}')
        check(got_v.startswith(exp_v) and got_t == exp_t and got_total == exp_total, f'EXAMPLE row {i + 1:<10}',
              f'{got_v} | {got_t} | total {got_total}')
    counts = [int(val('CyberArk summary', f'{c}4')) for c in 'ABCDEFGH']
    check(counts == SUMMARY, 'Summary counts        ', f'{counts} expected {SUMMARY}')
    check(val('Team 02', f'{v}{m.FIRST}') == '', 'Blank row stays blank  ', 'verdict is empty')
    print('FAILURES:', fails)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
