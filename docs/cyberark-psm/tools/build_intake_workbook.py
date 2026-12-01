"""Build the Attachment H intake workbook (account inventory and application intake).

Run: python3 docs/cyberark-psm/tools/build_intake_workbook.py
Output: docs/cyberark-psm/attachment-h-intake-workbook.xlsx
"""
import os
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

OUT = os.path.join(os.path.dirname(__file__), '..', 'attachment-h-intake-workbook.xlsx')
HEAD = PatternFill('solid', fgColor='1F3A5F')
EXAMPLE = PatternFill('solid', fgColor='EEF2F6')
THIN = Side(style='thin', color='C9D1DB')
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
ROWS = 300  # rows with validation

LISTS = {
    'Classification': ['OFFICIAL', 'PROTECTED', 'SECRET'],
    'YesNo': ['Yes', 'No', 'Unknown'],
    'TargetType': ['Windows server', 'Linux/Unix server', 'Network device', 'SQL Server', 'PostgreSQL',
                   'Other database', 'Virtualisation', 'Out-of-band (iLO/iDRAC)', 'Web console',
                   'Thick-client application', 'Security tool (CND)', 'Other'],
    'Access': ['RDP', 'SSH', 'Web browser', 'Thick client', 'Database client', 'Vendor console', 'Other'],
    'Auth': ['Local account', 'AD account', 'SSO / SAML', 'Certificate', 'Local + MFA', 'AD + MFA', 'Other'],
    'Rotation': ['Built-in CyberArk plugin', 'Marketplace plugin', 'API available (custom plugin)',
                 'Web form only (web CPM plugin)', 'SSH/Telnet dialogue (TPC plugin)', 'Not rotatable', 'Unknown'],
    'Tier': ['T0', 'T1', 'T2', 'T3', 'Concession', 'Not yet assessed'],
}


def header(ws, cols):
    for i, (name, width) in enumerate(cols, 1):
        c = ws.cell(row=1, column=i, value=name)
        c.font = Font(bold=True, color='FFFFFF')
        c.fill = HEAD
        c.alignment = Alignment(wrap_text=True, vertical='center')
        c.border = BOX
        ws.column_dimensions[c.column_letter].width = width
    ws.row_dimensions[1].height = 48
    ws.freeze_panes = 'B2'


def example(ws, row, values):
    for i, v in enumerate(values, 1):
        c = ws.cell(row=row, column=i, value=v)
        c.fill = EXAMPLE
        c.font = Font(italic=True, color='5B6B7F')
        c.border = BOX


def validate(ws, col_letter, list_name):
    n = len(LISTS[list_name])
    letter = chr(ord('A') + list(LISTS).index(list_name))
    dv = DataValidation(type='list', formula1=f"=Lists!${letter}$2:${letter}${n + 1}", allow_blank=True)
    dv.error = 'Choose a value from the list'
    dv.errorTitle = 'Invalid entry'
    ws.add_data_validation(dv)
    dv.add(f'{col_letter}2:{col_letter}{ROWS}')


wb = Workbook()

# Instructions
ws = wb.active
ws.title = 'Instructions'
ws.column_dimensions['A'].width = 110
lines = [
    ('CyberArk PSM — account inventory and application intake (Attachment H)', True),
    ('', False),
    ('Who completes it: each consuming team and CND. Return it to the CyberArk lead by week 4 of Phase 0.', False),
    ('Guidance, tiers, effort and test scenarios: attachment-h-application-integration.md in the impact assessment pack.', False),
    ('', False),
    ('1. Account inventory: one row per target type and account type (Appendix 5). "Accounts" is calculated.', False),
    ('2. Application intake: one row per application, console or tool used with a privileged account.', False),
    ('3. Use the drop-down lists. Write "Unknown" rather than leaving a cell blank.', False),
    ('4. Grey italic rows are examples: overwrite or delete them.', False),
    ('5. The "Tier" and "CyberArk notes" columns are completed by the CyberArk team after review.', False),
    ('', False),
    ('Classification: mark the workbook with the highest classification of its content before sharing.', True),
]
for r, (t, bold) in enumerate(lines, 1):
    ws.cell(row=r, column=1, value=t).font = Font(bold=bold, size=13 if r == 1 else 11)

# Account inventory (Appendix 5)
inv = wb.create_sheet('Account inventory')
cols = [('Team', 18), ('Classification', 14), ('Target type', 22), ('Application (if any)', 22),
        ('Number of targets', 11), ('Privileged account(s) per target', 22), ('Accounts per target', 11),
        ('Accounts', 10), ('Break-glass?', 11), ('Can it be rotated natively?', 26),
        ('Password used by services, tasks, scripts or agents?', 24), ('Client tool needed on PSM', 22),
        ('Test target in non-production', 22), ('Accountable owner', 18)]
header(inv, cols)
example(inv, 2, ['Example: Platform', 'PROTECTED', 'Windows server', '', 120, 'local Administrator', 1, None,
                 'Yes', 'Built-in CyberArk plugin', 'Unknown', 'RDP', 'win-test-01', 'Name'])
example(inv, 3, ['Example: Network', 'PROTECTED', 'Network device', '', 80, 'local admin', 1, None,
                 'Yes', 'SSH/Telnet dialogue (TPC plugin)', 'No', 'SSH', 'Lab switch', 'Name'])
for r in range(2, ROWS + 1):
    inv.cell(row=r, column=8, value=f'=IF(AND(ISNUMBER(E{r}),ISNUMBER(G{r})),E{r}*G{r},"")')
validate(inv, 'B', 'Classification'); validate(inv, 'C', 'TargetType'); validate(inv, 'I', 'YesNo')
validate(inv, 'J', 'Rotation'); validate(inv, 'K', 'YesNo')

# Application intake
app = wb.create_sheet('Application intake')
cols = [('Application', 22), ('Version', 10), ('Owning team', 16), ('Technical contact', 18),
        ('Classification', 14), ('Target type', 22), ('Access method', 16), ('Client software and version', 24),
        ('32/64-bit; runtime (Java, .NET); browsers', 24),
        ('Client licensed for multi-user RDS servers?', 18), ('Protocols and ports', 16),
        ('Authentication', 16), ('Extra login fields (domain, tenant, captcha, banner)', 24),
        ('Privileged accounts (number)', 12), ('Password change method', 26),
        ('Password used elsewhere (services, scripts, files)?', 18),
        ('File transfer / clipboard / printing needed?', 20), ('Administrators (total / at once)', 14),
        ('Non-production test instance in PROTECTED?', 16), ('Vendor CyberArk integration or Marketplace item', 24),
        ('Tier (CyberArk team)', 12), ('Indicative effort, days (CyberArk team)', 14), ('CyberArk notes', 30)]
header(app, cols)
example(app, 2, ['Example: vCenter', '8.0', 'Platform', 'Name', 'PROTECTED', 'Virtualisation', 'Web browser',
                 'Edge', '64-bit; Edge', 'Yes', 'HTTPS 443', 'Local account', 'No', 2,
                 'Built-in CyberArk plugin', 'No', 'No', '12 / 3', 'Yes', 'Unknown', 'T1', None, ''])
example(app, 3, ['Example: Vendor console X', '5.2', 'Application team', 'Name', 'PROTECTED',
                 'Thick-client application', 'Thick client', 'X Console 5.2', '32-bit; Java 11', 'Unknown',
                 'TCP 8443', 'Local + MFA', 'Tenant field', 1, 'API available (custom plugin)', 'Unknown',
                 'File transfer', '5 / 1', 'Unknown', 'Unknown', 'T3', None, 'MFA design needed'])
eff = {'T0': '0.5–1', 'T1': '1–3', 'T2': '3–8', 'T3': '8–20', 'Concession': '0', 'Not yet assessed': ''}
for r in range(2, ROWS + 1):
    f = '""'
    for k, v in reversed(list(eff.items())):
        f = f'IF(U{r}="{k}","{v}",{f})'
    app.cell(row=r, column=22, value='=' + f)
validate(app, 'E', 'Classification'); validate(app, 'F', 'TargetType'); validate(app, 'G', 'Access')
validate(app, 'J', 'YesNo'); validate(app, 'L', 'Auth'); validate(app, 'O', 'Rotation')
validate(app, 'P', 'YesNo'); validate(app, 'S', 'YesNo'); validate(app, 'U', 'Tier')

# Tiers reference
ref = wb.create_sheet('Tiers and effort')
header(ref, [('Tier', 12), ('Typical case', 60), ('Effort per application (days)', 18)])
for r, row in enumerate([
        ('T0', 'Built-in or certified Marketplace component for 14.6 (RDP, SSH and similar)', '0.5–1'),
        ('T1', 'Configuration only: web form auto-login, adapted Marketplace package', '1–3'),
        ('T2', 'Custom connector for a thick client with a standard login dialog', '3–8'),
        ('T3', 'Complex connector: MFA, Java or multi-window, embedded browser, dynamic controls', '8–20'),
        ('CPM: TPC', 'Custom Terminal Plugin Controller plugin for an SSH/Telnet dialogue', '2–5'),
        ('CPM: web', 'Custom web application CPM plugin', '5–10'),
        ('CPM: .NET/REST', 'Custom plugin using an application API', '5–15'),
        ('Upkeep', 'Regression of each custom item at each upgrade', '0.5–2 per upgrade')], 2):
    for c, v in enumerate(row, 1):
        ref.cell(row=r, column=c, value=v).border = BOX

# Lists
lst = wb.create_sheet('Lists')
for c, (name, values) in enumerate(LISTS.items(), 1):
    lst.cell(row=1, column=c, value=name).font = Font(bold=True)
    for r, v in enumerate(values, 2):
        lst.cell(row=r, column=c, value=v)
    lst.column_dimensions[lst.cell(row=1, column=c).column_letter].width = 30
lst.sheet_state = 'hidden'

wb.save(OUT)
print('written', os.path.normpath(OUT))
