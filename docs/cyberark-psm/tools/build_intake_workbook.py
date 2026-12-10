"""Build the Attachment H intake workbook: one sheet per consuming team, with an automatic verdict.

One workbook is sent to every consuming team. Each team fills its own tab (one row per application and
type of admin account) using drop-down answers only. Grey columns are formulas: they tell the CyberArk
team, without interpretation, whether each row needs a custom PSM connector, a custom CPM plugin, a
concession, or a follow-up. The "CyberArk summary" tab collects every team's rows.

Run:    python3 docs/cyberark-psm/tools/build_intake_workbook.py
Output: docs/cyberark-psm/attachment-h-intake-workbook.xlsx
Needs:  openpyxl (3.1+)
"""
import os
import sys

from openpyxl import Workbook
from openpyxl.formatting.rule import Rule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Protection, Side
from openpyxl.styles.differential import DifferentialStyle
from openpyxl.worksheet.datavalidation import DataValidation

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'attachment-h-intake-workbook.xlsx')

TEAM_TABS = 12           # blank team tabs (Team 01 .. Team 12)
FIRST, LAST = 9, 33      # data rows on each team tab (25 rows)
EXAMPLE_TAB = 'EXAMPLE - Secrets Mgmt'
CHECKED_ON = '2026-12-08'

NAVY = PatternFill('solid', fgColor='1F3A5F')
GREY = PatternFill('solid', fgColor='E7EAEE')
WHITE = PatternFill('solid', fgColor='FFFFFF')
YELLOW = PatternFill('solid', fgColor='FFF4CC')
THIN = Side(style='thin', color='B8C2CC')
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical='top')

# ---------------------------------------------------------------------------------------------------
# Answer lists (plain language). The verdict formulas compare against these exact strings.
# ---------------------------------------------------------------------------------------------------
RDP, SSH, WEB, DBT, APP = ('Remote desktop (RDP)', 'SSH / command line', 'Web browser',
                           'Database tool (SSMS, pgAdmin)', 'Installed desktop app')
AD, APPLOCAL, SRVLOCAL, SSO, CERT, TOKEN = ('Active Directory account', 'Local account in the app',
                                            'Local server account (Windows/Linux)', 'Single sign-on (SSO/SAML)',
                                            'Certificate / smart card', 'Token or API key only')
PLAIN, EXTRA, MFA, CAPTCHA = ('Username + password only', 'Also a drop-down or extra field',
                              'Also MFA / one-time code', 'CAPTCHA or consent page')
PW_AD, PW_WIN, PW_NIX, PW_DB, PW_NET, PW_API, PW_WEB, PW_NONE = (
    'Active Directory (domain)', 'Windows local account', 'Linux/Unix (passwd over SSH)', 'Database command',
    'Network device command line', 'Application API (REST)', 'Only in the web page', 'Cannot be changed')
VENDOR_YES = 'Yes - in CyberArk Marketplace'
NS = 'Not sure'

LISTS = {
    'Access': [RDP, SSH, WEB, DBT, APP, NS],
    'Account': [AD, APPLOCAL, SRVLOCAL, SSO, CERT, TOKEN, NS],
    'Login': [PLAIN, EXTRA, MFA, CAPTCHA, NS],
    'PwChange': [PW_AD, PW_WIN, PW_NIX, PW_DB, PW_NET, PW_API, PW_WEB, PW_NONE, NS],
    'Vendor': [VENDOR_YES, 'No', NS],
    'YesNo': ['Yes', 'No', NS],
    'Licence': ['Yes', 'No', 'Not needed (web or SSH)', NS],
    'Classification': ['OFFICIAL', 'PROTECTED', 'SECRET'],
}

# ---------------------------------------------------------------------------------------------------
# Official references, all read on the version-pinned 14.6 pages (rendered in a browser on CHECKED_ON).
# ---------------------------------------------------------------------------------------------------
DOCS = 'https://docs.cyberark.com/pam-self-hosted/14.6/en/content/'
REFS = [
    ('REF-1', 'CPM plugins: out-of-the-box plugins, Marketplace plugins and the three plugin engines '
              '(C++, .NET, Terminal Plugin Controller) used to build new ones', DOCS + 'pasimp/setting-up-supported-platforms.htm'),
    ('REF-2', 'Target account plugins: the list of out-of-the-box CPM plugins in 14.6 (operating systems, '
              'databases, network devices, applications, ...)', DOCS + 'landing%20pages/lpbuiltinplugins.htm'),
    ('REF-3', 'ODBC plugin: Database Credentials Management Framework, for databases with no out-of-the-box '
              'plugin (for example PostgreSQL)', DOCS + 'pasimp/odbcplugin.htm'),
    ('REF-4', 'Create CPM plugins for web applications (Web Application CPM Plugin Framework)',
     DOCS + 'plugins/cpm_webapplication.htm'),
    ('REF-5', 'PSM connectors: out-of-the-box connectors are created at install; others come from the '
              'Marketplace or are built as Custom Universal Connectors', DOCS + 'pasimp/psm_connectors.htm'),
    ('REF-6', 'Connection components: the list of out-of-the-box PSM and PSM for SSH components in 14.6',
     DOCS + 'pasref/options%20-%20connection%20components.htm'),
    ('REF-7', 'Web applications for PSM: configure a web connector from the generic component (WebForm fields, '
              'including extra fields, redirects and MFA code generation)', DOCS + 'pasimp/psm_webapplication.htm'),
    ('REF-8', 'CyberArk (Idira) Marketplace catalogue: plugins and connectors marked Certified (built and supported '
              'by CyberArk), Trusted (vendor) or Community. Browsing is public; downloading needs a customer login. '
              'The CyberArk lead searches it before any custom build', 'https://marketplace.idira.pan.dev/catalog/'),
    ('REF-9', 'PAM Self-Hosted 14.6 release notes (14.6 is the LTS version this design is pinned to)',
     DOCS + 'release%20notes/rn-whatsnew14-6.htm'),
    ('REF-10', 'HashiCorp Vault userpass auth API ("Update password on user": '
               'POST /v1/auth/userpass/users/:username/password)', 'https://developer.hashicorp.com/vault/api-docs/auth/userpass'),
    ('REF-11', 'Attachment H: tiers, effort, test scenarios and engineering standards',
     'attachment-h-application-integration.md'),
]

# Known products, from the 14.6 out-of-the-box lists (REF-2 plugins, REF-6 connection components).
# (product, capability, guidance, session component, session status, password plugin, password status, basis)
BUILT_IN, MARKET, NOT_OOTB = 'Built-in', 'Marketplace', 'Not available'
# A Marketplace item whose public guide states no support for 14.6: the verdict is CHECK until the CyberArk
# lead has downloaded and tested it. When confirmed, change its status to MARKET and regenerate.
MARKET_UNCONFIRMED = 'Marketplace, 14.6 not confirmed'
CHECK_146 = 'CHECK 14.6: '
MP = 'https://marketplace.idira.pan.dev/integrations/'
KNOWN = [
    ('Windows Server', 'Infrastructure',
     'No custom build. Sessions: PSM-RDP. Passwords: Windows Local Accounts or Windows Domain plugin.',
     'PSM-RDP', BUILT_IN, 'Windows Local Accounts plugin', BUILT_IN, 'REF-2, REF-6'),
    ('Linux / Unix server', 'Infrastructure',
     'No custom build. Sessions: PSM for SSH (PSMP-SSH). Passwords: Unix plugin (SSH keys: SSH Keys plugin).',
     'PSMP-SSH', BUILT_IN, 'Unix plugin', BUILT_IN, 'REF-2, REF-6'),
    ('Active Directory (domain admin accounts)', 'Identity',
     'No custom build. Windows Domain plugin. Any application whose admins log in with AD accounts gets '
     'built-in rotation this way.', 'PSM-RDP', BUILT_IN, 'Windows Domain plugin', BUILT_IN, 'REF-2, REF-6'),
    ('Microsoft SQL Server', 'Database',
     'No custom build when admins use SQL Server Management Studio (PSM-SQLServerMgmtStudio; SSMS installed on '
     'every PSM server). Passwords: Microsoft SQL Server plugin.',
     'PSM-SQLServerMgmtStudio', BUILT_IN, 'Microsoft SQL Server plugin', BUILT_IN, 'REF-2, REF-6'),
    ('Oracle Database', 'Database',
     'No custom build when admins use SQL*Plus or Toad (PSM-SQLPlus, PSM-TOAD). Passwords: Oracle Database plugin.',
     'PSM-SQLPlus or PSM-TOAD', BUILT_IN, 'Oracle Database plugin', BUILT_IN, 'REF-2, REF-6'),
    ('MySQL', 'Database',
     'No custom build. Passwords: built-in MySQL Server plugin. Sessions: "MySQL Workbench" connection component '
     'from the Marketplace (Trusted, supported by Oracle). Its guide was written for CyberArk 10.x (2019) and '
     'states no 14.x support, so the verdict is CHECK until CyberArk has tested it on 14.6. A different MySQL client needs a custom '
     'connector.',
     'MySQL Workbench (Trusted)', MARKET_UNCONFIRMED, 'MySQL Server plugin', BUILT_IN, 'REF-2, REF-6, REF-8',
     MP + 'mysql-workbench/'),
    ('PostgreSQL', 'Database',
     'No custom build. Passwords: "PostgreSQL" ODBC plugin from the Marketplace (Trusted; CyberArk 9.1 or higher). Sessions: "PostgreSQL '
     'pgAdmin 4" connection component (Community, pgAdmin 4 v9.x; no CyberArk version stated, so the verdict is CHECK until CyberArk has tested it on 14.6).',
     'PostgreSQL pgAdmin 4 (Community)', MARKET_UNCONFIRMED, 'PostgreSQL ODBC plugin (Trusted)', MARKET,
     'REF-2, REF-3, REF-6, REF-8', MP + 'postgresql/ ; ' + MP + 'postgresql-pgadmin-4/'),
    ('SAP HANA', 'Database',
     'Passwords: built-in SAP HANA plugin (also on the Marketplace, Certified, v21). No session component for '
     'a HANA client: custom connector.',
     '', NOT_OOTB, 'SAP HANA plugin', BUILT_IN, 'REF-2, REF-6, REF-8', MP + 'sap-hana/'),
    ('Cisco router / switch (IOS)', 'Network',
     'No custom build. Sessions: PSM for SSH (PSMP-SSH). Passwords: built-in Cisco Router plugin. '
     'Other network vendors (Juniper, Palo Alto, F5, ...) have no out-of-the-box plugin.',
     'PSMP-SSH', BUILT_IN, 'Cisco Router plugin', BUILT_IN, 'REF-2, REF-6'),
    ('VMware ESXi host', 'Virtualisation',
     'No custom build. Sessions: PSM for SSH. Passwords: built-in VMWare ESX/i plugin.',
     'PSMP-SSH', BUILT_IN, 'VMWare ESX/i plugin', BUILT_IN, 'REF-2, REF-6'),
    ('VMware vCenter (vSphere Client)', 'Virtualisation',
     'No custom build. Sessions: built-in PSM-VSPHERE. Passwords: "VMWare vCenter Web 7 - CPM" plugin for vCenter '
     'local accounts (Marketplace, Community, CyberArk 14 or higher, Web Application CPM Plugin Framework): test it in non-production '
     'first. AD-joined admins use the built-in Domain plugin.',
     'PSM-VSPHERE', BUILT_IN, 'VMWare vCenter Web 7 - CPM (Community)', MARKET, 'REF-2, REF-6, REF-8',
     MP + 'vmware-vcenter-web-7-cpm/'),
    ('HPE iLO', 'Out-of-band management',
     'No custom build. Passwords: "HP iLO - CPM" (Marketplace, Certified, CyberArk 9.1 or higher). Sessions: '
     '"HP iLO 5 - PSM" (Trusted, CyberArk 10.2 or higher; iLO 4 also listed).',
     'HP iLO 5 - PSM (Trusted)', MARKET, 'HP iLO - CPM (Certified)', MARKET, 'REF-2, REF-6, REF-8',
     MP + 'hp-ilo-cpm/ ; ' + MP + 'hp-ilo-5-psm/'),
    ('Dell iDRAC', 'Out-of-band management',
     'No custom build. Passwords: "Dell iDRAC" (Marketplace, Certified, v1.1.2; its guide covers iDRAC 10 over SSH '
     'on the TPC engine, CyberArk 12 or higher). Sessions: "Dell DRAC 9 - PSM" (Trusted, CyberArk 10.2 or higher; '
     'DRAC 8 also listed).',
     'Dell DRAC 9 - PSM (Trusted)', MARKET, 'Dell iDRAC (Certified)', MARKET, 'REF-2, REF-6, REF-8',
     MP + 'dell-idrac/ ; ' + MP + 'dell-drac-9-psm/'),
    ('HashiCorp Vault', 'Secrets Management',
     'No out-of-the-box plugin or component in 14.6, and no Vault plugin or connector on the Marketplace (searched '
     f'{CHECKED_ON}: "HashiCorp" returns only Terraform providers for CyberArk Secrets Manager). Web UI: configure '
     'a web connector (REF-7; the auth-method drop-down is an extra field). Admins on LDAP/AD login: built-in '
     'Domain plugin, no custom build. Vault-local "userpass" accounts: custom REST plugin using the HashiCorp '
     'password-update API (REF-10). Root token and unseal/recovery keys: not for PSM; Tier 0 offline custody '
     '(DEC-17).', '', NOT_OOTB, '', NOT_OOTB, 'REF-2, REF-6, REF-7, REF-8, REF-10', 'None found'),
]
KNOWN = [k if len(k) == 9 else k + ('Out of the box (no Marketplace download needed)',) for k in KNOWN]
APP_LIST = [k[0] for k in KNOWN] + ['Other (type the name)']
KP_RANGE = f"'Known products'!$A$3:$I${2 + len(KNOWN)}"
KP_SESSION, KP_SESSION_STATUS, KP_PLUGIN, KP_PLUGIN_STATUS = 4, 5, 6, 7

# Team-tab columns: (header, width, list name or None, help text for START HERE)
INPUT_COLS = [
    ('Application\n(pick or type)', 24, 'App',
     'The product name. Pick it from the list if it is there; otherwise type the name.'),
    ('Which admin accounts?\n(e.g. web admins, server root, break-glass)', 26, None,
     'Describe the group of accounts on this row. Use a new row for each different type of account.'),
    ('How do admins reach it?', 20, 'Access',
     'How an administrator opens it today: a remote desktop, an SSH command line, a web page, a database tool '
     'or a program installed on their PC.'),
    ('What account do they log in with?', 22, 'Account',
     'An Active Directory (domain) account, an account that exists only inside the application, a local '
     'Windows/Linux account, single sign-on, a certificate, or only a token/API key.'),
    ('What does the login screen ask for?', 22, 'Login',
     'Just a username and password, or also a drop-down/extra box (domain, tenant, method), a one-time code, '
     'or a CAPTCHA/consent page.'),
    ('How can the password be changed?', 24, 'PwChange',
     'The way the password can be changed without a person typing it: through AD, a Windows or Linux command, '
     'a database command, a network device command, the application\'s API, only in a web page, or not at all.'),
    ('Does the vendor offer a CyberArk integration?', 20, 'Vendor',
     'Pick "Yes" only if you know the vendor or the CyberArk Marketplace has a plugin or connector for it.'),
    ('How many servers or instances?', 11, 'Number',
     'A number: how many servers, devices or application instances have this account. Nearest 10 is fine for now.'),
    ('Accounts on each?', 10, 'Number',
     'A number: how many of these admin accounts each one has (usually 1). Count accounts, not people. '
     'Total = servers x accounts on each (for example 10 Linux servers each with root = 10).'),
    ('Is any of them an emergency (break-glass) account?', 14, 'YesNo',
     'Yes if any account on this row is kept for emergencies when normal access fails.'),
    ('Is the password also used by scripts, services or files?', 16, 'YesNo',
     'Yes if any script, scheduled task, service or configuration file holds this password. Changing it could '
     'break them.'),
    ('Is the client program licensed for shared servers?', 16, 'Licence',
     'Only for installed programs and database tools: can it legally be installed on shared multi-user (Remote '
     'Desktop Session Host) servers? Web and SSH do not need this.'),
    ('Is there a test copy in non-production?', 14, 'YesNo',
     'Yes if a test instance exists in PROTECTED non-production. CyberArk proves every connector there first.'),
    ('Notes', 28, None, 'Anything else CyberArk should know. Optional.'),
]
CALC_COLS = [
    ('Answers missing', 9),
    ('Total accounts', 9),
    ('Known product guidance', 40),
    ('Session: how CyberArk connects', 24),
    ('Password: how CyberArk rotates it', 26),
    ('CUSTOM BUILD NEEDED?', 26),
    ('Tier', 7),
    ('CyberArk effort (days)', 20),
    ('Official reference', 14),
]
NCOL_IN = len(INPUT_COLS)                       # 14 -> A..N
COL = {name: chr(ord('A') + i) for i, name in enumerate(
    ['app', 'accts', 'access', 'account', 'login', 'pw', 'vendor', 'num', 'per', 'bg', 'deps', 'lic', 'test',
     'notes', 'missing', 'total', 'known', 'session', 'rotation', 'verdict', 'tier', 'effort', 'ref'])}


def q(name):
    """Quote a sheet name for a formula."""
    return "'" + name.replace("'", "''") + "'"


def formulas(r):
    """Return the grey-column formulas for data row r (dict keyed by column key)."""
    c = {k: f'{v}{r}' for k, v in COL.items()}
    blank = f'{c["app"]}=""'

    def kp(col):
        return f'IFERROR(VLOOKUP({c["app"]},{KP_RANGE},{col},FALSE),"")'

    session = (
        f'=IF({blank},"",IF(COUNTBLANK({c["access"]}:{c["login"]})>0,"-",'
        f'IF(OR({c["access"]}="{NS}",{c["account"]}="{NS}",{c["login"]}="{NS}"),"CHECK",'
        f'IF({c["account"]}="{TOKEN}","NOT PSM: no password to inject",'
        f'IF({c["access"]}="{RDP}","Built-in: PSM-RDP",'
        f'IF({c["access"]}="{SSH}","Built-in: PSM for SSH",'
        f'IF(OR({c["account"]}="{SSO}",{c["account"]}="{CERT}",{c["login"]}="{MFA}",{c["login"]}="{CAPTCHA}"),'
        f'"CUSTOM: complex connector (T3)",'
        f'IF({kp(KP_SESSION_STATUS)}="{BUILT_IN}","Built-in: "&{kp(KP_SESSION)},'
        f'IF({kp(KP_SESSION_STATUS)}="{MARKET}","Marketplace: "&{kp(KP_SESSION)},'
        f'IF({kp(KP_SESSION_STATUS)}="{MARKET_UNCONFIRMED}","{CHECK_146}"&{kp(KP_SESSION)},'
        f'IF({c["access"]}="{WEB}","Configure: web connector",'
        f'IF({c["login"]}="{EXTRA}","CUSTOM: complex connector (T3)","CUSTOM: connector (T2)"))))))))))))')
    rotation = (
        f'=IF({blank},"",IF(COUNTBLANK({c["account"]})+COUNTBLANK({c["pw"]})>0,"-",'
        f'IF({c["account"]}="{AD}","Built-in: Windows Domain plugin",'
        f'IF(OR({c["account"]}="{NS}",{c["pw"]}="{NS}",{c["account"]}="{SSO}",{c["account"]}="{CERT}"),"CHECK",'
        f'IF({c["account"]}="{TOKEN}","NOT PSM: token, not a password",'
        f'IF({c["pw"]}="{PW_AD}","Built-in: Windows Domain plugin",'
        f'IF({c["pw"]}="{PW_WIN}","Built-in: Windows Local Accounts plugin",'
        f'IF({c["pw"]}="{PW_NIX}","Built-in: Unix plugin",'
        f'IF({c["pw"]}="{PW_NONE}","Concession: cannot be rotated",'
        f'IF({kp(KP_PLUGIN_STATUS)}="{BUILT_IN}","Built-in: "&{kp(KP_PLUGIN)},'
        f'IF({kp(KP_PLUGIN_STATUS)}="{MARKET}","Marketplace: "&{kp(KP_PLUGIN)},'
        f'IF({kp(KP_PLUGIN_STATUS)}="{MARKET_UNCONFIRMED}","{CHECK_146}"&{kp(KP_PLUGIN)},'
        f'IF({c["vendor"]}="{VENDOR_YES}","Marketplace plugin (CyberArk lead confirms)",'
        f'IF({c["pw"]}="{PW_DB}","CUSTOM: ODBC database plugin",'
        f'IF({c["pw"]}="{PW_NET}","CUSTOM: terminal (TPC) plugin",'
        f'IF({c["pw"]}="{PW_API}","CUSTOM: REST/.NET plugin","CUSTOM: web-app plugin"))))))))))))))))')
    s, rt = c['session'], c['rotation']
    verdict = (
        f'=IF({blank},"",IF({c["missing"]}>0,"INCOMPLETE: answer every white cell",'
        f'IF(AND({c["lic"]}="No",OR({c["access"]}="{APP}",{c["access"]}="{DBT}")),"BLOCKED: client not licensed",'
        f'IF(OR(LEFT({s},5)="CHECK",LEFT({rt},5)="CHECK"),"CHECK: CyberArk to follow up",'
        f'IF(OR(LEFT({s},7)="NOT PSM",LEFT({rt},7)="NOT PSM"),"NOT FOR PSM: offline custody or redesign",'
        f'IF(AND(LEFT({s},6)="CUSTOM",LEFT({rt},6)="CUSTOM"),"YES: custom connector + custom plugin",'
        f'IF(LEFT({s},6)="CUSTOM","YES: custom connector",'
        f'IF(LEFT({rt},6)="CUSTOM","YES: custom CPM plugin",'
        f'IF(LEFT({rt},10)="Concession","NO build: concession needed","NO: built-in, Marketplace or configuration")))))))))')
    tier = (f'=IF({blank},"",IF(LEFT({s},8)="Built-in","T0",IF(LEFT({s},9)="Configure","T1",'
            f'IF(OR(LEFT({s},11)="Marketplace",LEFT({s},10)="CHECK 14.6"),IF(IFERROR(SEARCH("Certified",{s}),0)>0,"T0","T1"),'
            f'IF(IFERROR(SEARCH("(T2)",{s}),0)>0,"T2",IF(IFERROR(SEARCH("(T3)",{s}),0)>0,"T3",'
            f'IF(LEFT({s},7)="NOT PSM","n/a","?")))))))')
    t = c['tier']
    conn_days = (f'IF({t}="T0","0.5-1",IF({t}="T1","1-3",IF({t}="T2","3-8",IF({t}="T3","8-20",'
                 f'IF({t}="n/a","0","?")))))')
    plug_days = (f'IF(LEFT({rt},8)="Built-in","0",IF(OR(LEFT({rt},11)="Marketplace",LEFT({rt},10)="CHECK 14.6"),"0.5-1",'
                 f'IF(IFERROR(SEARCH("ODBC",{rt}),0)>0,"1-3",'
                 f'IF(IFERROR(SEARCH("TPC",{rt}),0)>0,"2-5",IF(IFERROR(SEARCH("REST",{rt}),0)>0,"5-15",'
                 f'IF(IFERROR(SEARCH("web-app",{rt}),0)>0,"5-10",IF(LEFT({rt},10)="Concession","0",'
                 f'IF(LEFT({rt},7)="NOT PSM","0","?"))))))))')
    effort = f'=IF({blank},"","connector "&{conn_days}&" + plugin "&{plug_days})'
    conn_ref = (f'IF(OR({s}="-",{s}="CHECK",LEFT({s},7)="NOT PSM"),"",IF(LEFT({s},8)="Built-in","REF-6",'
                f'IF(LEFT({s},9)="Configure","REF-7",IF(OR(LEFT({s},11)="Marketplace",LEFT({s},10)="CHECK 14.6"),"REF-8","REF-5"))))')
    plug_ref = (f'IF(LEFT({rt},8)="Built-in","REF-2",'
                f'IF(OR(LEFT({rt},11)="Marketplace",LEFT({rt},10)="CHECK 14.6"),IF(OR(LEFT({s},11)="Marketplace",LEFT({s},10)="CHECK 14.6"),"","REF-8"),IF(IFERROR(SEARCH("ODBC",{rt}),0)>0,"REF-3",'
                f'IF(IFERROR(SEARCH("web-app",{rt}),0)>0,"REF-4",'
                f'IF(LEFT({rt},6)="CUSTOM","REF-1","")))))')
    # Every custom build: search the Marketplace first (REF-8), then follow the build standards (REF-11).
    build_ref = f'IF(LEFT({c["verdict"]},3)="YES","REF-8 REF-11","")'
    ref = f'=IF({blank},"",SUBSTITUTE(TRIM({conn_ref}&" "&{plug_ref}&" "&{build_ref})," ",", "))'
    known = (f'=IF({blank},"",IFERROR(VLOOKUP({c["app"]},{KP_RANGE},3,FALSE),'
             f'"Not in the catalogue: CyberArk lead checks the Marketplace (REF-8)"))')
    missing = f'=IF({blank},"",COUNTBLANK({c["access"]}:{c["test"]}))'
    total = (f'=IF({blank},"",IF(COUNT({c["num"]},{c["per"]})=2,'
             f'{c["num"]}*{c["per"]},""))')
    return {'missing': missing, 'total': total, 'known': known, 'session': session, 'rotation': rotation, 'verdict': verdict,
            'tier': tier, 'effort': effort, 'ref': ref}


def lists_ref(name):
    keys = list(LISTS) + ['App']
    letter = chr(ord('A') + keys.index(name))
    n = len(LISTS[name]) if name in LISTS else len(APP_LIST)
    # No leading "=": the stored list source must be a bare reference, or Numbers (and strict readers)
    # drop the drop-down.
    return f'Lists!${letter}$2:${letter}${n + 1}'


# Verdict colours. "Begins with" rules (not formula rules) so they also survive in Apple Numbers.
# Prefixes are distinct: "NO:" vs "NO build" vs "NOT FOR".
VERDICT_COLOURS = [('YES', 'F8D7DA'), ('NO:', 'D4EDDA'), ('NO build', 'FFF3CD'), ('NOT FOR', 'E2D9F3'),
                   ('CHECK', 'FFE8A1'), ('INCOMPLETE', 'FFE8A1'), ('BLOCKED', 'F5C6CB')]


def colour_verdicts(ws, cell_range, first_cell):
    for text, colour in VERDICT_COLOURS:
        style = DifferentialStyle(fill=PatternFill('solid', bgColor=colour), font=Font(bold=True))
        ws.conditional_formatting.add(cell_range, Rule(
            type='beginsWith', operator='beginsWith', text=text, dxf=style,
            formula=[f'LEFT({first_cell},{len(text)})="{text}"']))


def add_list_validation(ws, name, rng, strict=True):
    dv = DataValidation(type='list', formula1=lists_ref(name), allow_blank=True)
    if strict:
        dv.errorTitle, dv.error = 'Pick from the list', 'Please choose one of the answers in the drop-down list.'
    else:
        dv.errorStyle = 'information'
        dv.errorTitle, dv.error = 'Not in the list', 'That is fine: the name you typed will be kept.'
    dv.showErrorMessage = True
    ws.add_data_validation(dv)
    dv.add(rng)


def build_team_tab(wb, title, example_rows=None, team=None):
    ws = wb.create_sheet(title)
    ws.sheet_properties.tabColor = 'F2A900' if example_rows else '1F3A5F'
    ws['A1'] = ('EXAMPLE - read this, do not edit. ' if example_rows else '') + \
        'Team sheet: one row per application AND per type of admin account'
    ws['A1'].font = Font(bold=True, size=14, color='1F3A5F')
    ws['A2'] = ('Answer every WHITE cell using the drop-down lists. Not sure? Pick "Not sure" - never leave a '
                'cell blank. GREY columns are filled in automatically for the CyberArk team.')
    ws['A2'].font = Font(italic=True)
    labels = [('Team name', team[0] if team else None), ('Capability (for example: Secrets Management)',
              team[1] if team else None), ('Contact name and e-mail', team[2] if team else None),
              ('Highest classification of this sheet', team[3] if team else None)]
    for i, (label, value) in enumerate(labels, 3):
        a = ws.cell(row=i, column=1, value=label)
        a.font, a.alignment = Font(bold=True), Alignment(horizontal='right')
        ws.merge_cells(start_row=i, start_column=2, end_row=i, end_column=4)
        b = ws.cell(row=i, column=2, value=value)
        b.fill, b.border, b.protection = YELLOW, BOX, Protection(locked=bool(example_rows))
        for col in (3, 4):
            ws.cell(row=i, column=col).border = BOX
    add_list_validation(ws, 'Classification', 'B6')

    hdr_row = FIRST - 1
    for i, (name, width, *_rest) in enumerate(INPUT_COLS + [(n, w) for n, w in CALC_COLS], 1):
        cell = ws.cell(row=hdr_row, column=i, value=name)
        calc = i > NCOL_IN
        cell.font = Font(bold=True, color='1F3A5F' if calc else 'FFFFFF')
        cell.fill = GREY if calc else NAVY
        cell.alignment = Alignment(wrap_text=True, vertical='center', horizontal='center')
        cell.border = BOX
        ws.column_dimensions[cell.column_letter].width = width
    ws.cell(row=hdr_row - 1, column=NCOL_IN + 1, value='CyberArk team only (automatic) >>').font = \
        Font(bold=True, color='5B6B7F')
    ws.row_dimensions[hdr_row].height = 66

    for r in range(FIRST, LAST + 1):
        for i in range(1, NCOL_IN + 1):
            cell = ws.cell(row=r, column=i)
            cell.fill, cell.border, cell.alignment = WHITE, BOX, WRAP
            cell.protection = Protection(locked=bool(example_rows))
        for key, f in formulas(r).items():
            cell = ws[f'{COL[key]}{r}']
            cell.value, cell.fill, cell.border, cell.alignment = f, GREY, BOX, WRAP
            cell.protection = Protection(locked=True)
    if example_rows:
        for r, row in enumerate(example_rows, FIRST):
            for i, v in enumerate(row, 1):
                ws.cell(row=r, column=i, value=v)

    rng = lambda key: f'{COL[key]}{FIRST}:{COL[key]}{LAST}'  # noqa: E731
    add_list_validation(ws, 'App', rng('app'), strict=False)
    for key, name in [('access', 'Access'), ('account', 'Account'), ('login', 'Login'), ('pw', 'PwChange'),
                      ('vendor', 'Vendor'), ('bg', 'YesNo'), ('deps', 'YesNo'), ('lic', 'Licence'),
                      ('test', 'YesNo')]:
        add_list_validation(ws, name, rng(key))
    num = DataValidation(type='whole', operator='greaterThanOrEqual', formula1='0', allow_blank=True)
    num.errorTitle, num.error, num.showErrorMessage = 'Number only', 'Please type a whole number (0 or more).', True
    ws.add_data_validation(num)
    num.add(rng('num'))
    num.add(rng('per'))

    colour_verdicts(ws, rng('verdict'), f'{COL["verdict"]}{FIRST}')

    ws.freeze_panes = f'B{FIRST}'
    ws.protection.sheet = True            # no password: protects formulas from accidental edits only
    ws.protection.formatColumns = False
    ws.protection.formatRows = False
    ws.protection.autoFilter = False
    ws.protection.sort = False
    return ws


EXAMPLE_TEAM = ('Example: Secrets Engineering', 'Secrets Management', 'Name, e-mail', 'PROTECTED')
EXAMPLE_ROWS = [
    ['HashiCorp Vault', 'Vault web UI administrators (log in through LDAP with their AD admin account)',
     WEB, AD, EXTRA, PW_AD, 'No', 1, 6, 'No', 'No', 'Not needed (web or SSH)', 'Yes',
     'One Vault cluster, six AD admin accounts. Auth-method drop-down on the login page counts as an extra field.'],
    ['HashiCorp Vault', 'Break-glass "userpass" administrator (account exists only inside Vault)',
     WEB, APPLOCAL, EXTRA, PW_API, 'No', 1, 2, 'Yes', 'No', 'Not needed (web or SSH)', 'Yes',
     'Vault API can change it: POST /v1/auth/userpass/users/<name>/password.'],
    ['HashiCorp Vault', 'Vault server operating-system root (RHEL)',
     SSH, SRVLOCAL, PLAIN, PW_NIX, 'No', 6, 1, 'No', 'No', 'Not needed (web or SSH)', 'Yes',
     'Six Vault nodes, one root account each.'],
    ['HashiCorp Vault', 'Initial root token and unseal / recovery keys',
     SSH, TOKEN, PLAIN, PW_NONE, 'No', 1, 1, 'Yes', 'No', 'Not needed (web or SSH)', 'Yes',
     'Not a password. Held offline in Tier 0 custody.'],
]


def build(path=OUT, test_rows=None):
    wb = Workbook()

    # START HERE ---------------------------------------------------------------------------------------
    ws = wb.active
    ws.title = 'START HERE'
    ws.sheet_properties.tabColor = '2E7D32'
    ws.column_dimensions['A'].width = 6
    ws.column_dimensions['B'].width = 46
    ws.column_dimensions['C'].width = 100
    ws['B1'] = 'CyberArk PSM - application intake (Attachment H)'
    ws['B1'].font = Font(bold=True, size=16, color='1F3A5F')
    ws['B2'] = ('One workbook, shared by every consuming team. Each team fills its OWN tab. It takes about '
                '15 minutes per application.')
    steps = [
        'Pick an empty tab named "Team 01", "Team 02" ... You may rename the tab to your team name.',
        'Fill the yellow boxes at the top: team name, capability (for example "Secrets Management"), contact, '
        'classification.',
        'Add one row for each application your administrators use. If the same application has different kinds '
        'of admin accounts (web admins, server root, break-glass), give each kind its own row.',
        'Answer every white cell from the drop-down list. If you do not know, pick "Not sure". Never leave a '
        'cell blank.',
        'Do not type in the grey columns. They are worked out automatically for the CyberArk team.',
        f'Stuck? Look at the "{EXAMPLE_TAB}" tab: a team that runs HashiCorp Vault has filled it in.',
        'Save the workbook and send it back to the CyberArk lead by week 4 of Phase 0.',
    ]
    ws['B4'] = 'What to do'
    ws['B4'].font = Font(bold=True, size=13)
    for i, s in enumerate(steps, 5):
        ws.cell(row=i, column=1, value=i - 4).font = Font(bold=True, size=12)
        ws.cell(row=i, column=2, value=s).alignment = WRAP
        ws.merge_cells(start_row=i, start_column=2, end_row=i, end_column=3)
        ws.row_dimensions[i].height = 32
    row = 5 + len(steps) + 1
    ws.cell(row=row, column=2, value='What each question means').font = Font(bold=True, size=13)
    row += 1
    for c, h in ((2, 'Question'), (3, 'What to answer')):
        cell = ws.cell(row=row, column=c, value=h)
        cell.font, cell.fill = Font(bold=True, color='FFFFFF'), NAVY
    for name, _w, _l, help_text in INPUT_COLS:
        row += 1
        ws.cell(row=row, column=2, value=name.replace('\n', ' ')).alignment = WRAP
        ws.cell(row=row, column=3, value=help_text).alignment = WRAP
        for c in (2, 3):
            ws.cell(row=row, column=c).border = BOX
        ws.row_dimensions[row].height = 30
    row += 2
    ws.cell(row=row, column=2, value='What the CyberArk verdict means').font = Font(bold=True, size=13)
    meanings = [
        ('NO: built-in, Marketplace or configuration', 'CyberArk already supports it. Nothing to build.'),
        ('NO build: concession needed', 'The password cannot be rotated. Security approves an exception.'),
        ('YES: custom connector', 'CyberArk must build a PSM connector so the session can log in for you.'),
        ('YES: custom CPM plugin', 'CyberArk must build a plugin to change the password automatically.'),
        ('YES: custom connector + custom plugin', 'Both of the above.'),
        ('CHECK: CyberArk to follow up', 'An answer was "Not sure" or needs a design decision, or the Marketplace item for your product is not yet confirmed for 14.6. CyberArk will call you.'),
        ('BLOCKED: client not licensed', 'The program cannot be installed on shared servers. Procurement must fix the licence.'),
        ('NOT FOR PSM: offline custody or redesign', 'A token or key, not a password. Handled outside PSM (for example Tier 0 offline custody).'),
        ('INCOMPLETE: answer every white cell', 'Some answers are missing on that row.'),
    ]
    for label, text in meanings:
        row += 1
        ws.cell(row=row, column=2, value=label).font = Font(bold=True)
        ws.cell(row=row, column=3, value=text).alignment = WRAP
        for c in (2, 3):
            ws.cell(row=row, column=c).border = BOX
    row += 2
    ws.cell(row=row, column=2, value='Mark the workbook with the highest classification of its content before '
            'sharing it.').font = Font(bold=True, color='9C2A2A')
    ws.protection.sheet = True

    # Team tabs ----------------------------------------------------------------------------------------
    build_team_tab(wb, EXAMPLE_TAB, example_rows=EXAMPLE_ROWS, team=EXAMPLE_TEAM)
    team_tabs = [f'Team {i:02d}' for i in range(1, TEAM_TABS + 1)]
    for t in team_tabs:
        build_team_tab(wb, t)
    if test_rows:  # used by the self-test only
        ws_t = wb['Team 01']
        for r, row_vals in enumerate(test_rows, FIRST):
            for i, v in enumerate(row_vals, 1):
                ws_t.cell(row=r, column=i, value=v)

    # CyberArk summary ---------------------------------------------------------------------------------
    sm = wb.create_sheet('CyberArk summary')
    sm.sheet_properties.tabColor = '9C2A2A'
    sm['A1'] = 'CyberArk summary - every row from every team tab (automatic; filter column H)'
    sm['A1'].font = Font(bold=True, size=14, color='1F3A5F')
    cols = [('Team', 22, None), ('Capability', 20, None), ('Application', 22, 'app'),
            ('Which admin accounts?', 32, 'accts'), ('Total accounts', 9, 'total'), ('Session', 26, 'session'),
            ('Password rotation', 30, 'rotation'), ('CUSTOM BUILD NEEDED?', 30, 'verdict'), ('Tier', 7, 'tier'),
            ('Effort (days)', 24, 'effort'), ('Reference', 14, 'ref'), ('Break-glass?', 10, 'bg'),
            ('Used by scripts?', 10, 'deps'), ('Test copy?', 10, 'test')]
    counts = [('Rows', None), ('YES: custom build', '"YES*"'), ('NO: built-in / config', '"NO:*"'),
              ('NO build: concession', '"NO build*"'), ('CHECK', '"CHECK*"'), ('INCOMPLETE', '"INCOMPLETE*"'),
              ('BLOCKED', '"BLOCKED*"'), ('NOT FOR PSM', '"NOT FOR*"')]
    tabs = [EXAMPLE_TAB] + team_tabs
    first_s = 6
    last_s = first_s + len(tabs) * (LAST - FIRST + 1) - 1
    for i, (label, crit) in enumerate(counts, 1):
        sm.cell(row=3, column=i, value=label).font = Font(bold=True)
        f = (f'=SUM(B4:{chr(ord("A") + len(counts) - 1)}4)' if crit is None
             else f'=COUNTIF($H${first_s}:$H${last_s},{crit})')
        sm.cell(row=4, column=i, value=f).font = Font(bold=True, size=13)
    for i, (name, width, _k) in enumerate(cols, 1):
        cell = sm.cell(row=first_s - 1, column=i, value=name)
        cell.font, cell.fill, cell.border = Font(bold=True, color='FFFFFF'), NAVY, BOX
        cell.alignment = Alignment(wrap_text=True, vertical='center')
        sm.column_dimensions[cell.column_letter].width = width
    r = first_s
    for tab in tabs:
        for src in range(FIRST, LAST + 1):
            a = f'{q(tab)}!${COL["app"]}${src}'
            for i, (_n, _w, key) in enumerate(cols, 1):
                if key is None:
                    target = f'{q(tab)}!$B${3 if i == 1 else 4}'
                else:
                    target = f'{q(tab)}!${COL[key]}${src}'
                sm.cell(row=r, column=i, value=f'=IF({a}="","",{target}&"")' if key != 'total'
                        else f'=IF({a}="","",{target})')
            r += 1
    sm.auto_filter.ref = f'A{first_s - 1}:{chr(ord("A") + len(cols) - 1)}{last_s}'
    sm.freeze_panes = f'D{first_s}'
    colour_verdicts(sm, f'H{first_s}:H{last_s}', f'H{first_s}')

    # Known products -----------------------------------------------------------------------------------
    kp = wb.create_sheet('Known products')
    kp['A1'] = (f'Known products (checked {CHECKED_ON}). "Built-in" = ships with PAM Self-Hosted 14.6 (Target account '
                'plugins REF-2, Connection components REF-6). "Marketplace" = listed in the CyberArk Marketplace '
                'catalogue (REF-8) as Certified (CyberArk), Trusted (vendor) or Community: download it, no build. '
                '"Marketplace, 14.6 not confirmed" = listed, but its public guide does not state 14.6 support: the '
                'verdict is CHECK until the CyberArk lead downloads and tests it, then changes the status to '
                '"Marketplace". "Not available" = neither: custom build.')
    kp['A1'].font = Font(bold=True, size=12, color='1F3A5F')
    kp['A1'].alignment = WRAP
    kp.merge_cells('A1:I1')
    kp.row_dimensions[1].height = 64
    for i, (h, w) in enumerate([('Product', 30), ('Capability', 18), ('CyberArk guidance', 70),
                                ('Session component', 26), ('Session status', 14),
                                ('Password plugin', 30), ('Password status', 14), ('Source', 20),
                                ('Marketplace listing (REF-8)', 60)], 1):
        cell = kp.cell(row=2, column=i, value=h)
        cell.font, cell.fill, cell.border = Font(bold=True, color='FFFFFF'), NAVY, BOX
        cell.alignment = Alignment(wrap_text=True, vertical='center')
        kp.column_dimensions[cell.column_letter].width = w
    for r, row_vals in enumerate(KNOWN, 3):
        for i, v in enumerate(row_vals, 1):
            cell = kp.cell(row=r, column=i, value=v)
            cell.alignment, cell.border = WRAP, BOX
    kp.protection.sheet = True

    # CyberArk reference -------------------------------------------------------------------------------
    rf = wb.create_sheet('CyberArk reference')
    rf['A1'] = 'Official references and how the verdict is decided'
    rf['A1'].font = Font(bold=True, size=14, color='1F3A5F')
    rf['A2'] = (f'The platform is CyberArk PAM Self-Hosted 14.6. Every CyberArk documentation link is the '
                f'version-pinned 14.6 page, read on {CHECKED_ON}. The Marketplace catalogue (REF-8) needs a CyberArk '
                'Technical Community login, so the CyberArk lead searches it before any custom build starts.')
    for i, (h, w) in enumerate([('Ref', 8), ('Document', 70), ('Link', 90)], 1):
        cell = rf.cell(row=4, column=i, value=h)
        cell.font, cell.fill = Font(bold=True, color='FFFFFF'), NAVY
        rf.column_dimensions[cell.column_letter].width = w
    for r, (ref_id, title, url) in enumerate(REFS, 5):
        rf.cell(row=r, column=1, value=ref_id).font = Font(bold=True)
        rf.cell(row=r, column=2, value=title).alignment = WRAP
        link = rf.cell(row=r, column=3, value=url)
        if url.startswith('http'):
            link.hyperlink, link.font = url, Font(color='0563C1', underline='single')
    r = 5 + len(REFS) + 1
    rf.cell(row=r, column=1, value='Decision rules (applied in the grey columns, in this order)').font = \
        Font(bold=True, size=13)
    rules = [
        'Any white cell empty -> INCOMPLETE.',
        'Installed program or database tool whose client is not licensed for shared servers -> BLOCKED '
        '(client-licensing risk).',
        '"Not sure" in access, account, login or password answers, or SSO/certificate login -> CHECK.',
        'Token or API key only -> NOT FOR PSM (no password to inject or rotate; Tier 0 or redesign).',
        'Session: RDP -> built-in PSM-RDP (T0); SSH -> built-in PSM for SSH (T0); SSO, certificate, MFA or CAPTCHA '
        '-> custom complex connector (T3); product with an out-of-the-box 14.6 component on "Known products" '
        '(for example SSMS, SQL*Plus, Toad, vSphere) -> built-in (T0); a Marketplace component listed there (for example iLO, DRAC) -> Marketplace (T0 if Certified, otherwise T1), but one whose guide does not state 14.6 support (MySQL Workbench, pgAdmin 4) -> CHECK until the CyberArk lead has tested it; web page -> configure a web connector (T1, '
        'REF-7); any other database tool or installed program -> custom connector (T2), or T3 with an extra login field.',
        'Password: AD account -> built-in Domain plugin; Windows local -> Windows Local Accounts plugin; '
        'Linux/Unix -> Unix plugin; cannot be changed -> concession; product with an out-of-the-box 14.6 plugin '
        'on "Known products" (for example SQL Server, Oracle, MySQL, SAP HANA, Cisco Router, ESX/i) -> built-in; a Marketplace plugin listed there (for example PostgreSQL, iLO, iDRAC, vCenter local accounts) -> Marketplace; '
        'vendor Marketplace item -> Marketplace plugin (CyberArk lead confirms); otherwise database -> custom ODBC '
        'plugin (REF-3), network device -> custom TPC plugin, API -> custom REST/.NET plugin, web page only -> '
        'custom web-app plugin (REF-4).',
        '"No" or "Not sure" about a vendor integration means custom until the CyberArk lead finds a Marketplace '
        'item (REF-8). Every YES verdict therefore starts with a Marketplace search, never with a build.',
        'Effort per tier and plugin type follows Attachment H (REF-11).',
    ]
    for rule in rules:
        r += 1
        rf.cell(row=r, column=2, value=rule).alignment = WRAP
        rf.row_dimensions[r].height = 32 if len(rule) > 100 else 16
    rf.protection.sheet = True

    # Lists (hidden) -----------------------------------------------------------------------------------
    lst = wb.create_sheet('Lists')
    all_lists = dict(LISTS, App=APP_LIST)
    for c, (name, values) in enumerate(all_lists.items(), 1):
        lst.cell(row=1, column=c, value=name).font = Font(bold=True)
        for rr, v in enumerate(values, 2):
            lst.cell(row=rr, column=c, value=v)
    lst.sheet_state = 'hidden'
    lst.protection.sheet = True

    wb.save(path)
    return path


if __name__ == '__main__':
    out = build(sys.argv[1] if len(sys.argv) > 1 else OUT)
    print('written', os.path.normpath(out))
