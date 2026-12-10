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
    (row('Windows Server', 'local admin', m.RDP, m.SRVLOCAL, m.PLAIN, m.PW_WIN), 'NO:', 'T0'),
    (row('ThickApp', 'admin', m.APP, m.APPLOCAL, m.PLAIN, m.PW_API, lic='Yes'),
     'YES: custom connector + custom plugin', 'T2'),
    (row('WebApp', 'admin', m.WEB, m.APPLOCAL, m.PLAIN, m.PW_WEB), 'YES: custom CPM plugin', 'T1'),
    (row('WebApp2', 'admin', m.WEB, m.APPLOCAL, m.PLAIN, m.PW_WEB, vendor=m.VENDOR_YES), 'NO:', 'T1'),
    (row('ThickApp2', 'admin', m.APP, m.APPLOCAL, m.PLAIN, m.PW_API, lic='No'), 'BLOCKED', 'T2'),
    (row('Unknown', 'admin', NS, m.APPLOCAL, m.PLAIN, m.PW_API), 'CHECK', '?'),
    (row('Partial', 'admin', m.WEB, m.APPLOCAL, None, m.PW_API), 'INCOMPLETE', '?'),
    (row('TokenApp', 'token', m.WEB, m.TOKEN, m.PLAIN, m.PW_NONE), 'NOT FOR PSM', 'n/a'),
    (row('SSOApp', 'admin', m.WEB, m.SSO, m.PLAIN, m.PW_WEB), 'CHECK', 'T3'),
    (row('MFAApp', 'admin', m.WEB, m.APPLOCAL, m.MFA, m.PW_NONE), 'YES: custom connector', 'T3'),
    # Known product with an out-of-the-box 14.6 plugin: the team's "No" must not cause a false custom build.
    (row('Cisco router / switch (IOS)', 'enable', m.SSH, m.APPLOCAL, m.PLAIN, m.PW_NET), 'NO:', 'T0'),
    (row('Juniper SRX', 'root', m.SSH, m.APPLOCAL, m.PLAIN, m.PW_NET), 'YES: custom CPM plugin', 'T0'),
    # SSMS is an out-of-the-box component and SQL Server an out-of-the-box plugin.
    (row('Microsoft SQL Server', 'sa', m.DBT, m.APPLOCAL, m.PLAIN, m.PW_DB, lic='Yes'), 'NO:', 'T0'),
    (row('ThickExtra', 'admin', m.APP, m.AD, m.EXTRA, m.PW_AD, lic='Yes'), 'YES: custom connector', 'T3'),
    # PostgreSQL: Marketplace ODBC plugin (Trusted, 9.1+) but pgAdmin 4 states no PAM version -> CHECK, T1.
    (row('PostgreSQL', 'postgres', m.DBT, m.APPLOCAL, m.PLAIN, m.PW_DB, lic='Yes'), 'CHECK', 'T1'),
    # MySQL: built-in plugin; MySQL Workbench component written for 10.x, 14.6 unconfirmed -> CHECK, T1.
    (row('MySQL', 'root', m.DBT, m.APPLOCAL, m.PLAIN, m.PW_DB, lic='Yes'), 'CHECK', 'T1'),
    # vCenter: PSM-VSPHERE built in + Marketplace vCenter Web 7 CPM plugin (Community) -> no build, T0.
    (row('VMware vCenter (vSphere Client)', 'administrator@vsphere.local', m.WEB, m.APPLOCAL, m.PLAIN, m.PW_WEB),
     'NO:', 'T0'),
    # Unknown database, team says Marketplace has it -> no build (CyberArk lead confirms).
    (row('CockroachDB', 'root', m.WEB, m.APPLOCAL, m.PLAIN, m.PW_DB, vendor=m.VENDOR_YES), 'NO:', 'T1'),
    # Unknown database tool, nothing anywhere -> custom connector + custom ODBC plugin.
    (row('Neo4j', 'neo4j', m.DBT, m.APPLOCAL, m.PLAIN, m.PW_DB, lic='Yes'),
     'YES: custom connector + custom plugin', 'T2'),
    # HPE iLO: Marketplace PSM component (Trusted) and Certified CPM plugin -> no build.
    (row('HPE iLO', 'Administrator', m.WEB, m.APPLOCAL, m.PLAIN, m.PW_WEB), 'NO:', 'T1'),
    # HashiCorp Vault userpass: nothing on the Marketplace -> custom plugin.
    (row('HashiCorp Vault', 'userpass admin', m.WEB, m.APPLOCAL, m.EXTRA, m.PW_API), 'YES: custom CPM plugin', 'T1'),
]
# Expected text in the Password-rotation column for selected cases (index -> prefix)
ROTATION = {10: 'Built-in: Cisco Router plugin', 12: 'Built-in: Microsoft SQL Server plugin',
            14: 'Marketplace: PostgreSQL ODBC plugin (Trusted)', 15: 'Built-in: MySQL Server plugin',
            16: 'Marketplace: VMWare vCenter Web 7 - CPM', 17: 'Marketplace plugin', 18: 'CUSTOM: ODBC database plugin',
            19: 'Marketplace: HP iLO - CPM (Certified)', 20: 'CUSTOM: REST/.NET plugin'}
SESSION = {12: 'Built-in: PSM-SQLServerMgmtStudio', 14: 'CHECK 14.6: PostgreSQL pgAdmin 4',
           15: 'CHECK 14.6: MySQL Workbench', 16: 'Built-in: PSM-VSPHERE', 19: 'Marketplace: HP iLO 5 - PSM'}
# Exact reference lists (no duplicates; every YES ends with the Marketplace search and build standards)
REF = {0: 'REF-6, REF-2', 11: 'REF-6, REF-1, REF-8, REF-11', 14: 'REF-8', 15: 'REF-8, REF-2',
       16: 'REF-6, REF-8', 17: 'REF-7, REF-8', 18: 'REF-5, REF-3, REF-8, REF-11', 19: 'REF-8'}
EXAMPLE = [('NO:', 'T1', 6), ('YES: custom CPM plugin', 'T1', 2), ('NO:', 'T0', 6),
           ('NOT FOR PSM', 'n/a', 1)]
# Rows, YES, NO, NO build, CHECK, INCOMPLETE, BLOCKED, NOT FOR PSM (test rows + example rows)
SUMMARY = [25, 8, 9, 0, 4, 1, 1, 2]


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
        check(got_v.startswith(exp_v) and got_t == exp_t, f'{r[0][:22]:22}', f'{got_v} | {got_t}')
    for col, expected in (('rotation', ROTATION), ('session', SESSION)):
        for i, prefix in expected.items():
            got = str(val('Team 01', f'{m.COL[col]}{m.FIRST + i}'))
            check(got.startswith(prefix), f'{CASES[i][0][0][:14]:14} {col:8}', got)
    for i, exp in REF.items():
        got = str(val('Team 01', f'{m.COL["ref"]}{m.FIRST + i}'))
        check(got == exp, f'{CASES[i][0][0][:14]:14} ref     ', f'{got} expected {exp}')

    # File structure that other spreadsheet apps (Apple Numbers) depend on.
    import openpyxl
    wb = openpyxl.load_workbook(path)
    ws = wb['Team 01']
    lists = [dv.formula1 for dv in ws.data_validations.dataValidation if dv.type == 'list']
    check(lists and all(not f.startswith('=') for f in lists), 'Drop-down sources     ',
          f'{len(lists)} lists, none start with "=" ({lists[0]})')
    flagged = [c.coordinate for row in ws.iter_rows() for c in row
               if isinstance(c.value, str) and 'ISNUMBER(' in c.value]
    check(not flagged, 'No ISNUMBER (Numbers)  ', f'{len(flagged)} formulas use ISNUMBER, which Numbers flags')
    rules = [r for cf in ws.conditional_formatting for r in cf.rules]
    check(rules and all(r.type == 'beginsWith' for r in rules), 'Verdict colour rules  ',
          f'{len(rules)} rules, all "beginsWith"')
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
