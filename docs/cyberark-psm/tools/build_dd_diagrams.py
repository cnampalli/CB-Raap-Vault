#!/usr/bin/env python3
"""Build the detailed-design diagrams as SVG (standard library only).

Usage:  python3 docs/cyberark-psm/tools/build_dd_diagrams.py
Output: docs/cyberark-psm/dd-images/*.svg

These are the engineering-grade figures for the detailed design. They reuse the
accepted house style (the SVG helper in build_diagrams.py) but carry the extra
detail an implementer needs: protocols and ports on every link, trust levels,
initiators, and failover behaviour. Laid out by hand on a grid.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_diagrams import SVG, INK, MUTED, LINE, RED, sequence  # noqa: E402

# Redirect output to the detailed-design image directory.
import build_diagrams as _bd  # noqa: E402
_bd.OUT = os.path.join(HERE, '..', 'dd-images')
OUT = _bd.OUT


# =====================================================================
def dd_logical():
    """DD-1 Logical solution architecture (one classification), with protocols."""
    s = SVG(1260, 700, 'Logical solution architecture (one classification)')
    s.text(20, 24, 'Logical architecture — one classification (OFFICIAL, PROTECTED, SECRET are identical).', 13, 'bold')
    s.text(20, 44, 'Each pool is split evenly across the primary and secondary sites. Links show protocol and TCP port; initiator at the tail.', 11, 'normal', MUTED)

    s.zone(20, 70, 210, 230, 'Z1 / Z2  Presentation', 'user', 'trust: low')
    s.box(35, 108, 180, 52, 'Admin / CND', 'dedicated workstations', icon='user', accent='#5B6B7F')
    s.box(35, 170, 180, 52, 'A18: only source', 'to PVWA and pools', icon='user', accent='#5B6B7F')
    s.box(35, 232, 180, 52, 'Auditors', 'recording retrieval', icon='user', accent='#5B6B7F')

    s.zone(260, 70, 230, 230, 'Z3  Access', 'access', 'medium')
    s.box(275, 108, 200, 52, 'F5 LTM virtual servers', 'pass-through + SNAT', icon='lb', accent='#0F7C8C')
    s.box(275, 170, 200, 52, 'PVWA x4', 'existing; PKIPN, ticketing', kind='existing', icon='server')
    s.box(275, 232, 200, 52, 'F5 DNS wide IPs', 'site selection', icon='lb', accent='#0F7C8C')

    s.zone(520, 70, 230, 230, 'Z4a / Z4b  Session', 'session', 'highest / Tier 0')
    s.box(535, 108, 200, 56, 'PSM x4 (+ CND x2)', 'Windows 2022, RDSH', icon='server')
    s.box(535, 176, 200, 56, 'PSMP x4 (+ CND x2)', 'RHEL 8, AD Bridge', icon='server')
    s.text(535, 262, 'Isolated, recorded; credentials never shown.', 10, 'normal', MUTED)

    s.zone(780, 70, 460, 230, 'Z5 Core / Z6 Mgmt / Z9 Admin', 'core', 'highest')
    s.box(795, 108, 200, 52, 'Vault + DR Vault', 'existing; encrypted', kind='existing', icon='db', accent='#9B2C2C')
    s.box(1015, 108, 210, 52, 'CPM x2', 'existing; rotation', kind='existing', icon='gear', accent='#6B4FA0')
    s.box(795, 176, 200, 52, 'PTA (active + DR)', 'analytics, bypass', icon='shield', accent='#6B4FA0')
    s.box(1015, 176, 210, 52, 'Vault admin VMs x2', 'PARClient only', icon='server', accent='#4A2E7A')
    s.text(795, 262, 'Standalone, hardened; administered only through PSM from Z9.', 10, 'normal', MUTED)

    s.zone(520, 340, 230, 110, 'Z7  Targets', 'target', 'varies')
    s.box(535, 378, 200, 56, 'Targets', 'Win / Linux / net / DB / web', icon='server', accent='#2E7D4F')

    s.zone(20, 480, 1220, 110, 'Z8  Enterprise services (same classification)', 'ent', 'high')
    for i, (a, b) in enumerate([('AD / DNS / NTP', 'identity, time'), ('PKI, CRL / OCSP', 'via proxy'),
                                ('ServiceNow', 'ticket validation'), ('Cribl -> Splunk -> DSOC', 'logs, use cases'),
                                ('Monitoring', 'health, F5 drain')]):
        s.box(35 + i * 240, 518, 225, 54, a, b, kind='existing', icon='server', accent='#6E6E6E')

    # primary flows, annotated with protocol/port
    s.edge([(230, 134), (260, 134)], 'HTTPS 443', (245, 118), lsize=9.5)
    s.edge([(230, 196), (260, 196)], '3389 / 22', (245, 196), lsize=9.5)
    s.edge([(475, 134), (520, 134)], 'F5 -> node\n3389 / 22', (497, 112), lsize=9)
    s.edge([(535, 204), (505, 204), (505, 190), (475, 190)], 'PSMP\nticket 443', (497, 224), lsize=9)
    s.edge([(735, 134), (795, 134)], '1858 credential', (765, 118), lsize=9.5)
    s.edge([(895, 160), (895, 176)], 'audit\n6514', (930, 168), lsize=9)
    s.edge([(635, 232), (635, 340)], 'targets 3389/22/\n1433/5432/443', (635, 320), lsize=9)
    s.edge([(300, 300), (300, 480)], 'ServiceNow 443;\nCRL/OCSP proxy', (300, 410), lsize=9.5)
    s.edge([(900, 300), (900, 480)], 'logs 6514 / 9997', (900, 410), lsize=9.5)
    s.legend(790, 345, [('new', 'New component'), ('existing', 'Existing component'), ('flow', 'Flow (protocol/port, initiator at tail)')])
    s.save('dd-fig01-logical-architecture.svg')


# =====================================================================
def dd_zones():
    """DD-2 Network segmentation and firewall flows, port-annotated."""
    s = SVG(1260, 940, 'Network segmentation and firewall flows')
    s.text(20, 24, 'Network segmentation — default-deny between every zone; only the flows below are permitted (one classification).', 13, 'bold')
    s.text(20, 44, 'Each arrow: flow id, TCP port(s), initiator at the tail. Existing components dashed. SNAT keeps the firewall the zone boundary.', 11, 'normal', MUTED)

    s.zone(40, 70, 330, 110, 'Z1  User', 'user', 'low')
    s.box(55, 100, 145, 64, 'Admin WS', 'A18', icon='user', accent='#5B6B7F')
    s.box(210, 100, 145, 64, 'Auditor WS', None, icon='user', accent='#5B6B7F')
    s.zone(400, 70, 200, 110, 'Z2  CND', 'cnd', 'low')
    s.box(415, 100, 170, 64, 'CND WS', 'A13', icon='user', accent='#3A4FA0')

    s.zone(40, 230, 560, 100, 'Z3  PAM access', 'access', 'medium')
    s.box(55, 258, 265, 56, 'F5 LTM virtual servers', 'psm, psmp, psm-cnd, psmp-cnd', icon='lb', accent='#0F7C8C')
    s.box(335, 258, 250, 56, 'PVWA x4', 'existing', kind='existing', icon='server')

    s.zone(40, 380, 270, 110, 'Z4a  Session consumer', 'session', 'highest / Tier 0')
    s.box(55, 408, 115, 64, 'PSM x4', 'Win 2022', icon='server')
    s.box(180, 408, 115, 64, 'PSMP x4', 'RHEL 8', icon='server')
    s.zone(330, 380, 270, 110, 'Z4b  Session CND', 'cnd', 'high')
    s.box(345, 408, 115, 64, 'PSM x2', None, icon='server', accent='#3A4FA0')
    s.box(470, 408, 115, 64, 'PSMP x2', None, icon='server', accent='#3A4FA0')

    s.zone(40, 540, 270, 110, 'Z5  PAM core', 'core', 'highest')
    s.box(55, 568, 115, 64, 'Vault', 'existing', kind='existing', icon='db', accent='#9B2C2C')
    s.box(180, 568, 115, 64, 'DR Vault', 'existing', kind='existing', icon='db', accent='#9B2C2C')
    s.zone(330, 540, 270, 110, 'Z6  PAM management', 'mgmt', 'high')
    s.box(345, 568, 115, 64, 'CPM x2', 'existing', kind='existing', icon='gear', accent='#6B4FA0')
    s.box(470, 568, 115, 64, 'PTA x2', 'active + DR', icon='shield', accent='#6B4FA0')
    s.zone(40, 700, 270, 110, 'Z9  PAM administration', 'admin', 'highest')
    s.box(55, 728, 255, 64, 'Vault admin VM x2', 'one per site', icon='server', accent='#4A2E7A')

    s.zone(330, 700, 270, 110, 'Z7  Targets', 'target', 'varies')
    s.box(345, 728, 115, 64, 'Servers', 'Win/Linux/net', icon='server', accent='#2E7D4F')
    s.box(470, 728, 115, 64, 'DB / Web', 'SQL/PG/OOB', icon='db', accent='#2E7D4F')

    s.zone(900, 70, 320, 740, 'Z8  Enterprise services', 'ent', 'high')
    for i, (a, b) in enumerate([('F5 DNS (GTM)', 'wide IPs, iQuery 4353'), ('AD / DNS / NTP', '53/88/389/636/464/445'),
                                ('PKI CRL / OCSP', 'via proxy; CDP in SECRET'), ('ServiceNow', '443'),
                                ('Cribl -> Splunk -> DSOC', '6514 / 9997'), ('Monitoring', 'iControl REST 443'),
                                ('Patching / EDR / backup', 'operations'), ('Ansible controller', 'WinRM 5986 / SSH')]):
        s.box(915, 100 + i * 86, 290, 64, a, b, kind='existing', icon='server', accent='#6E6E6E')

    s.edge([(130, 180), (130, 230)], 'F1 443; F2 3389/22', (160, 205), lsize=9)
    s.edge([(500, 180), (500, 205), (320, 205), (320, 230)], 'F1 443; F3 3389/22', (430, 212), lsize=9)
    s.edge([(150, 330), (150, 380)], 'F5 3389/22', (150, 355), lsize=9.5)
    s.edge([(250, 314), (250, 352), (430, 352), (430, 380)], 'F5 3389/22', (340, 352), lsize=9)
    s.edge([(455, 380), (455, 360), (545, 360), (545, 314)], 'F6 443 (PSMP ticket)', (545, 345), dashed=True, lsize=9)
    s.edge([(110, 490), (110, 540)], 'F9 1858', (110, 515), lsize=9.5)
    s.edge([(400, 490), (400, 515), (240, 515), (240, 540)], 'F9 1858', (320, 515), lsize=9)
    s.edge([(150, 650), (150, 700)], 'F10 9022', (175, 675), lsize=9.5)
    s.edge([(310, 595), (330, 595)], 'F12 6514', (322, 582), lsize=9)
    s.edge([(345, 760), (315, 760), (315, 650), (300, 650)], 'F23/24 target', (300, 695), lsize=9)
    s.edge([(500, 650), (500, 700)], 'F25 CPM', (540, 675), lsize=9)
    s.edge([(600, 285), (915, 285)], 'F7/F8 443; proxy', (760, 272), lsize=9.5)
    s.edge([(600, 120), (915, 120)], 'F4 DNS 53', (760, 108), lsize=9.5)
    s.edge([(915, 450), (870, 450), (870, 600), (600, 600)], 'F15/F16/F21', (870, 525), lsize=9)
    s.edge([(600, 760), (640, 760), (640, 290), (900, 290)], None, color=LINE)
    s.pill(345, 835, 255, 24, 'F26 direct paths DENIED at enforcement (G6)', RED, size=10)
    s.legend(640, 380, [('new', 'New component'), ('existing', 'Existing component'),
                        ('flow', 'Allowed flow (Fn, port, initiator)'), ('deny', 'Denied at enforcement')])
    s.save('dd-fig02-network-zones-ports.svg')


# =====================================================================
def dd_sites():
    """DD-3 Site topology, high availability and load balancing."""
    s = SVG(1260, 760, 'Site topology, high availability and load balancing')
    s.text(20, 24, 'Site topology, HA and load balancing (one classification). F5 DNS selects a site; an F5 LTM pair balances local nodes only.', 13, 'bold')
    s.box(500, 50, 260, 54, 'Users (Z1 / Z2)', 'resolve wide IP, then connect', icon='user', accent='#5B6B7F')
    s.box(500, 130, 260, 54, 'F5 DNS wide IPs', 'active-active, TTL 30 s, no DNS persistence', icon='lb', accent='#0F7C8C')
    s.edge([(630, 104), (630, 130)], '1  DNS resolve', (690, 117), lsize=10)

    for side, x, label in (('P', 30, 'Primary site'), ('S', 660, 'Secondary site')):
        s.zone(x, 210, 560, 500, label, 'site')
        s.zone(x + 15, 245, 530, 86, 'Z3  Access', 'access')
        s.box(x + 30, 273, 250, 44, 'F5 LTM HA pair', 'pass-through, SNAT, src persistence', icon='lb', accent='#0F7C8C')
        s.box(x + 295, 273, 235, 44, 'PVWA x2', 'active', kind='existing', icon='server')
        s.zone(x + 15, 350, 530, 104, 'Z4a / Z4b  Session', 'session')
        s.box(x + 30, 380, 160, 58, 'Consumer PSM x2', '+ contingency', icon='server')
        s.box(x + 200, 380, 160, 58, 'Consumer PSMP x2', None, icon='server')
        s.box(x + 370, 380, 160, 58, 'CND PSM/PSMP x1', None, icon='server', accent='#3A4FA0')
        zx = ({'Z9': x + 15, 'Z6': x + 195, 'Z5': x + 385} if side == 'P'
              else {'Z5': x + 15, 'Z6': x + 195, 'Z9': x + 385})
        s.zone(zx['Z5'], 474, 160, 104, 'Z5  Core', 'core')
        s.zone(zx['Z6'], 474, 175, 104, 'Z6  Mgmt', 'mgmt')
        s.zone(zx['Z9'], 474, 160, 104, 'Z9  Admin', 'admin')
        if side == 'P':
            s.box(zx['Z5'] + 10, 506, 140, 58, 'Vault', 'ACTIVE', kind='existing', icon='db', accent='#9B2C2C')
            s.box(zx['Z6'] + 10, 500, 155, 32, 'CPM active', None, kind='existing', accent='#6B4FA0')
            s.box(zx['Z6'] + 10, 538, 155, 32, 'PTA active', None, accent='#6B4FA0')
            s.box(zx['Z9'] + 10, 506, 140, 58, 'Vault admin VM', None, icon='server', accent='#4A2E7A')
        else:
            s.box(zx['Z5'] + 10, 506, 140, 58, 'DR Vault', 'PASSIVE', kind='existing', icon='db', accent='#9B2C2C')
            s.box(zx['Z6'] + 10, 500, 155, 32, 'CPM standby', None, kind='existing', accent='#6B4FA0')
            s.box(zx['Z6'] + 10, 538, 155, 32, 'PTA passive DR', None, accent='#6B4FA0')
            s.box(zx['Z9'] + 10, 506, 140, 58, 'Vault admin VM', None, icon='server', accent='#4A2E7A')
        s.edge([(x + 155, 317), (x + 155, 380)], 'local only', (x + 155, 350), lsize=9.5)
        s.add(f'<rect x="{x + 15}" y="590" width="530" height="104" rx="4" fill="#FFFFFF" stroke="#C9D1DB"/>')
        s.text(x + 30, 608, 'On loss of this site:', 11, 'bold')
        if side == 'P':
            txt = ['F5 DNS answers with the secondary only (RTO < 5 min, TTL 30 s).',
                   'Vault fails over to the DR Vault: RTO 1 h, RPO 15 min.',
                   'Secondary CPM/admin VM take over; DR PTA promoted (RTO 4 h).']
        else:
            txt = ['F5 DNS answers with the primary only.',
                   'At least half of each pool remains (NFR1); Vault unchanged.',
                   'Contingency nodes raise surviving-site capacity.']
        for i, t in enumerate(txt):
            s.text(x + 30, 634 + i * 20, '•  ' + t, 10.5, 'normal', INK)

    s.edge([(560, 157), (155, 157), (155, 273)], '2a  3389/22', (320, 145), lsize=9.5)
    s.edge([(700, 157), (785, 157), (785, 273)], '2b  3389/22', (745, 145), lsize=9.5)
    s.edge([(560, 548), (685, 548)], 'replication 1858', (620, 564), lsize=9.5)
    s.edge([(475, 438), (475, 506)], '1858', (500, 460), lsize=9.5)
    s.legend(1000, 50, [('new', 'New component'), ('existing', 'Existing component'), ('flow', 'Session / resolve flow')])
    s.save('dd-fig03-sites-ha-lb.svg')


# =====================================================================
def dd_pkipn():
    parts = [('User', 'card + PIN', 'user'), ('F5', 'TCP 443 pass-thru', 'access'),
             ('PVWA (IIS)', 'existing', 'access'), ('CRL / OCSP', 'via proxy', 'ent'),
             ('Vault', 'existing', 'core'), ('Directory', 'this classification', 'ent')]
    msgs = [(0, 1, 'HTTPS to wide IP (TLS 1.2+/1.3)', False), (1, 2, 'Pass through to local PVWA node', False),
            (2, 0, 'TLS: request client certificate (TLS 1.3 post-handshake)', True),
            (0, 0, 'Select card cert; PIN unlocks non-exportable key; card signs', False),
            (0, 2, 'Client certificate + signature', False),
            (2, 2, 'ValidatePKICertificate: chain to trusted issuing CA; no SHA-1/MD5/self-signed', False),
            (2, 3, 'Revocation: OCSP, CRL fallback (fail-closed)', False), (3, 2, '!Good, else login refused', True),
            (2, 2, 'Read UPN from SAN Principal Name', False),
            (2, 4, 'Resolve logon by userPrincipalName', False), (4, 5, 'Find LDAP user by UPN; read groups', False),
            (5, 4, 'User + groups, else "user not found"', True), (4, 2, 'Authorised to CyberArk', True),
            (2, 0, 'PVWA session established; logon audited', True)]
    sequence('dd-fig04-pkipn-login.svg', 'PKIPN smart-card login to PVWA (sequence)', parts, msgs, 660)


def dd_rdp():
    parts = [('User', 'smart card', 'user'), ('PVWA', 'existing', 'access'), ('ServiceNow', 'existing', 'ent'),
             ('F5 VIP', 'site-local', 'access'), ('PSM', 'Win 2022', 'session'),
             ('Vault', 'existing', 'core'), ('Target', 'Win/DB/web', 'target')]
    msgs = [(0, 1, 'PKIPN login (HTTPS 443)', False), (0, 1, 'Select account, Connect, enter ticket', False),
            (1, 2, 'Validate ticket (HTTPS 443)', False), (2, 1, 'Eligible = true', True),
            (1, 0, 'One-time RDP file (token)', True), (0, 3, 'mstsc -> wide IP (RDP 3389)', False),
            (3, 4, 'SNAT to healthy local node', False), (4, 5, 'Fetch credential 1858 (never shown)', False),
            (4, 6, 'RDP/TLS+NLA / DB 1433,5432 / web 443', False), (4, 0, 'Isolated, recorded session', True),
            (4, 5, 'Upload recording at session end (1858)', False)]
    sequence('dd-fig05-rdp-session.svg', 'RDP, database and web session (sequence)', parts, msgs, 560)


def dd_ssh():
    parts = [('User', 'native SSH', 'user'), ('F5 VIP', 'site-local', 'access'), ('PSMP', 'RHEL 8', 'session'),
             ('PVWA', 'existing', 'access'), ('ServiceNow', 'existing', 'ent'), ('Vault', 'existing', 'core'),
             ('Target', 'Linux/net', 'target')]
    msgs = [(0, 1, 'ssh user@account@target@psmp (22)', False), (1, 2, 'SNAT to healthy local node', False),
            (2, 0, 'AuthN: AD + PVWA MFA-caching key', True), (2, 0, 'Prompt: ticketing system + ticket ID', True),
            (0, 2, 'Ticket ID', False), (2, 3, 'Validate via PVWA (443)', False), (3, 4, 'Check ticket (443)', False),
            (4, 3, 'Eligible = true', True), (3, 2, 'Result', True), (2, 5, 'Fetch credential (1858)', False),
            (2, 6, 'SSH with credential (22)', False), (2, 0, 'Recorded session (keystrokes)', True)]
    sequence('dd-fig06-ssh-session.svg', 'SSH session through PSMP (sequence)', parts, msgs, 580)


# =====================================================================
def dd_credential():
    """DD-7 Credential lifecycle and CPM rotation."""
    s = SVG(1200, 470, 'Credential lifecycle and CPM rotation')
    s.text(20, 24, 'Credential lifecycle — onboarding, CPM verify/change/reconcile, and break-glass check-out.', 13, 'bold')
    s.text(20, 44, 'Rotation is applied only after the account owner signs the dependency checklist (WP29) to protect hard-coded credentials.', 11, 'normal', MUTED)
    flow = [('Discover', 'inventory + deps\n(WP29)'), ('Onboard', 'platform, Safe,\nrole, CPM policy'),
            ('Verify', 'CPM checks\ncredential valid'), ('Change', 'CPM rotates\non schedule'),
            ('Reconcile', 'fix drift to\nknown value')]
    for i, (a, b) in enumerate(flow):
        x = 20 + i * 232
        s.box(x, 90, 200, 64, a, b, accent='#1F5FA8' if i < 2 else '#6B4FA0', icon='gear' if i >= 2 else 'doc')
        if i:
            s.edge([(x - 32, 122), (x, 122)])
    s.edge([(1148, 122), (1170, 122), (1170, 190), (120, 190), (120, 154)], 'on each platform schedule', (640, 190), lsize=10)

    s.add('<rect x="20" y="250" width="1160" height="200" rx="6" fill="#FBEDED" stroke="#9B2C2C" stroke-width="1.3"/>')
    s.text(36, 274, 'Break-glass check-out (every break-glass account; exclusive, dual control, ticket)', 12, 'bold', '#9B2C2C')
    bg = [('Request', 'account + ticket'), ('Dual-control', 'approval'), ('Exclusive', 'check-out'),
          ('Use', 'via PSM or Retrieve'), ('Check-in', 'or auto at timeout'), ('CPM rotates', 'one-time password')]
    for i, (a, b) in enumerate(bg):
        x = 40 + i * 188
        s.box(x, 320, 165, 58, a, b, accent='#9B2C2C' if i in (1, 2) else '#1F5FA8')
        if i:
            s.edge([(x - 23, 349), (x, 349)])
    s.box(300, 405, 180, 34, 'Rejected -> denied', None, accent=RED)
    s.edge([(300, 349), (300, 405)], None, color=RED)
    s.box(760, 405, 200, 34, 'DSOC alert on every use', None, accent='#B26B00')
    s.edge([(840, 378), (840, 405)])
    s.save('dd-fig07-credential-rotation.svg')


# =====================================================================
def dd_logging():
    """DD-8 Logging, monitoring and detection pipeline."""
    s = SVG(1200, 540, 'Logging, monitoring and detection pipeline')
    s.text(20, 24, 'Logging and detection — every source to Splunk via Cribl over TLS; Vault audit to PTA; DSOC triages use cases.', 13, 'bold')
    s.text(20, 44, 'The F5 logs the original client address (behind SNAT) to Splunk, joined to the session logs. SECRET content copied via the CDS.', 11, 'normal', MUTED)
    srcs = [('PSM / PSMP', 'session, recording meta'), ('PVWA', 'login, Connect, ticket'),
            ('CPM', 'rotation'), ('Vault', 'audit (XSL syslog)'),
            ('F5', 'client-address join'), ('ServiceNow', 'validation result'), ('OS / EDR', 'host events')]
    for i, (a, b) in enumerate(srcs):
        s.box(20, 80 + i * 60, 240, 48, a, b, accent='#1F5FA8', icon='server')
    s.box(340, 230, 180, 70, 'Cribl', 'route, filter, TLS', kind='existing', icon='gear', accent='#6E6E6E')
    s.box(600, 230, 180, 70, 'Splunk', 'index, dashboards', kind='existing', icon='db', accent='#6E6E6E')
    s.box(860, 230, 180, 70, 'DSOC', 'triage, runbooks 24x7', kind='existing', icon='shield', accent='#6E6E6E')
    for i in range(len(srcs)):
        s.edge([(260, 104 + i * 60), (320, 104 + i * 60), (320, 255), (340, 255)], None)
    s.edge([(520, 265), (600, 265)], '6514/9997', (560, 252), lsize=9.5)
    s.edge([(780, 265), (860, 265)], 'alerts', (820, 252), lsize=9.5)
    s.box(340, 360, 180, 64, 'Vault audit', 'session + AD activity', kind='existing', icon='db', accent='#9B2C2C')
    s.box(600, 360, 180, 64, 'PTA', 'analytics, bypass', icon='shield', accent='#6B4FA0')
    s.box(860, 360, 180, 64, 'PVWA + Splunk', 'PTA alerts', kind='existing', icon='server', accent='#6E6E6E')
    s.edge([(520, 392), (600, 392)], '6514', (560, 380), lsize=9.5)
    s.edge([(780, 392), (860, 392)], 'alerts', (820, 380), lsize=9.5)
    s.add('<rect x="340" y="450" width="700" height="72" rx="4" fill="#F7F9FB" stroke="#C9D1DB"/>')
    s.text(356, 470, 'Minimum use cases (core before Wave 1; full before first enforcement):', 10.5, 'bold')
    s.text(356, 490, 'revocation-check login spikes; emergency path; break-glass; Retrieve outside break-glass; direct non-PSM', 10, 'normal', INK)
    s.text(356, 507, 'logon to a target; PTA high-risk; CPM failure; upload failure; privileged AD group change; admin session.', 10, 'normal', INK)
    s.legend(20, 440, [('new', 'New component'), ('existing', 'Existing component'), ('flow', 'Log / alert over TLS')])
    s.save('dd-fig08-logging-detection.svg')


# =====================================================================
def dd_breakglass():
    """DD-9 Break-glass tiers and outage decision paths (reuses the tier-matrix style)."""
    s = SVG(1200, 560, 'Break-glass tiers and outage paths')
    s.text(20, 18, 'Break-glass tiering breaks the two lock-out loops (CyberArk-recovery creds in CyberArk; AD-recovery creds unusable when AD is down).', 12, 'bold')
    cols = [('Tier 0  Recover the platforms', 'core', '#9B2C2C',
             'Offline only: sealed, split-knowledge', 'envelopes in a safe at each site',
             'DSRM, emergency domain admin,\nVault Master + recovery key,\nhypervisor/iLO, PAM network, F5'),
            ('Tier 1  Keep critical services alive', 'mgmt', '#6B4FA0',
             'In CyberArk + offline escrow', 'refreshed after every rotation',
             'Admin of BIA-critical servers,\ncore network, hypervisors,\ncrown-jewel databases (cap 50)'),
            ('Tier 2  Everything else', 'session', '#1F5FA8',
             'In CyberArk only', 'normal PSM/PSMP + check-out',
             'All other privileged and\nbreak-glass accounts')]
    x0, cw, gap = 230, 300, 20
    for i, (t, kind, col, a, b, ex) in enumerate(cols):
        x = x0 + i * (cw + gap)
        s.zone(x, 40, cw, 200, t, kind)
        s.box(x + 15, 72, cw - 30, 50, a, b, icon='shield' if i == 0 else 'db', accent=col)
        s.text(x + 15, 142, 'Contains', 10.5, 'bold', MUTED)
        s.text(x + 15, 188, ex, 10.5, 'normal', INK)
    s.text(20, 120, 'Rotate on use,', 11, 'bold')
    s.text(20, 138, 'then reseal (T0, T1)', 11, 'normal', MUTED)
    s.text(20, 168, 'Dual control, logbook,', 11, 'normal', MUTED)
    s.text(20, 186, 'DSOC alert on use', 11, 'normal', MUTED)
    rows = [('Normal operation', ['Sealed; not used', 'PVWA check-out', 'PSM / PSMP sessions']),
            ('Active Directory down', ['Open: DSRM, console,\nemergency domain admin', 'Retrieve via CyberArk\ninternal emergency users', 'Wait for AD']),
            ('CyberArk down (Vault + DR)', ['Open: Vault Master + key,\nconsoles; rebuild Vault', 'Release from\noffline escrow', 'Wait (DR Vault first)']),
            ('AD and CyberArk down', ['Open: recover AD,\nthen CyberArk', 'Release from\noffline escrow', 'Wait'])]
    y0 = 258
    s.text(20, y0 + 12, 'Scenario', 11.5, 'bold')
    for j, (label, cells) in enumerate(rows):
        y = y0 + 28 + j * 64
        s.add(f'<rect x="20" y="{y}" width="{x0 + 3 * cw + 2 * gap - 20}" height="56" rx="4" fill="{"#F7F9FB" if j % 2 == 0 else "#FFFFFF"}" stroke="#DDE3EA"/>')
        s.text(32, y + 28, label, 11.5, '600')
        for i, c in enumerate(cells):
            x = x0 + i * (cw + gap)
            col = cols[i][2]
            wait = c.startswith('Wait') or c.startswith('Sealed')
            s.add(f'<rect x="{x + 15}" y="{y + 8}" width="{cw - 30}" height="40" rx="20" fill="{"#FFFFFF" if wait else col}" stroke="{col}" stroke-width="1.2"/>')
            s.text(x + cw / 2, y + 28, c, 10.5, '600', col if wait else '#FFFFFF', 'middle')
    s.save('dd-fig09-breakglass-outage.svg')


if __name__ == '__main__':
    for f in (dd_logical, dd_zones, dd_sites, dd_pkipn, dd_rdp, dd_ssh,
              dd_credential, dd_logging, dd_breakglass):
        f()
    print('written to', os.path.normpath(OUT))
