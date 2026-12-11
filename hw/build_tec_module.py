"""TEC driver module (LM5175, one 2S TEC string) schematic generator - rev B (2026-12-12).

rev B: REVIEW_018 T-1..T-10 + LM5175 datasheet check (external boot diodes, VOSNS at
output capacitor, RT 150k = 174 kHz, SYNC AC-coupled <= 3.3 V peak).

Sources: docs/CIRCUIT_DETAIL_02_tec_module.md v1.1, CIRCUIT_DETAIL_01 v1.4 sec.2,
REVIEW_017: R-1 PGOOD blanking, R-2 EN series R, R-3 AGND_S series R,
R-4 BIAS gated by module VIN, S-5 V_SET sink clamped during blanking.
Schematic text is English (KiCad stroke font has no Hangul).
Run: python3 build_tec_module.py  ->  tec_module/tec_module.kicad_sch
"""
import sys, json
sys.path.insert(0, '.')
from schgen import Sheet

S = Sheet('TEC driver module - LM5175, one 2S TEC string', paper='A2', rev='B',
          date='2026-12-12', company='Wasabi smart farm  (github.com/hooblanc/wasabi)',
          comments=('Ref: CIRCUIT_DETAIL_02 v1.3 / DETAIL_01 v1.5 / REVIEW_017, 018',
                    'Values marked * : confirm with LM5175 datasheet + TI quickstart',
                    'DRAFT for review - not released for fabrication'))

DEV = 'Device'
F0603R, F0603C = 'Resistor_SMD:R_0603_1608Metric', 'Capacitor_SMD:C_0603_1608Metric'
F1210 = 'Capacitor_SMD:C_1210_3225Metric'

def R(ref, val, x, y, n1, n2, rot=0, fp=F0603R, spec=None, **kw):
    S.sym(ref, DEV, 'R', val, x, y, rot, {'1': n1, '2': n2}, fp=fp, fields={'Spec': spec} if spec else None, **kw)
def C(ref, val, x, y, n1, n2, rot=0, fp=F0603C, spec=None, **kw):
    S.sym(ref, DEV, 'C', val, x, y, rot, {'1': n1, '2': n2}, fp=fp, fields={'Spec': spec} if spec else None, **kw)
def CP(ref, val, x, y, n1, n2, fp='Capacitor_SMD:CP_Elec_10x10.5', spec=None, **kw):
    S.sym(ref, DEV, 'C_Polarized', val, x, y, 0, {'1': n1, '2': n2}, fp=fp, fields={'Spec': spec} if spec else None)

def row(parts, x0, y, dx=15.24):
    for i, p in enumerate(parts):
        kind, ref, val, n1, n2, *rest = p
        kw = rest[0] if rest else {}
        {'R': R, 'C': C, 'CP': CP}[kind](ref, val, x0 + i * dx, y, n1, n2, **kw)

# ------------------------------------------------------------------ frames
S.frame(10, 15, 125, 150, '1. CONNECTORS (main board / TEC string)')
S.frame(130, 15, 265, 150, '2. INPUT CAPS / MODULE 3.3 V / BIAS SWITCH')
S.frame(270, 15, 420, 150, '3. 4-SWITCH POWER STAGE')
S.frame(425, 15, 584, 150, '4. OUTPUT CAPS / CURRENT SENSE / OUTPUT')
S.frame(10, 155, 205, 330, '5. LM5175 CONTROLLER')
S.frame(210, 155, 345, 330, '6. EN INPUT / START-UP BLANKING / V_SET CURRENT SINK')
S.frame(350, 155, 584, 330, '7. INDEPENDENT PROTECTION / MOD_OK / MODULE NTC')
S.frame(10, 335, 584, 410, '8. DESIGN NOTES')

# ------------------------------------------------------------------ 1. connectors
J1 = {'1': 'VIN', '2': 'VIN', '3': 'PGND', '4': 'PGND'}
S.sym('J1', 'Connector_Generic', 'Conn_02x02_Odd_Even', 'POWER Mini-Fit Jr 2x2', 50.8, 38.1, 0, J1,
      fp='Connector_Molex:Molex_Mini-Fit_Jr_5566-04A_2x02_P4.20mm_Vertical', stub=5.08,
      refpos=((52.07, 29.21, 0, ''), (52.07, 31.75, 0, '')),
      fields={'Spec': 'Mini-Fit Jr 2x2, 9 A/pin, latching, polarized'})
J3 = {'1': '+12V_IN', '2': 'PGND', '3': 'AGND_S', '4': 'SYNC_IN', '5': 'EN_IN', '6': 'PGND', '7': 'V_SET_IN',
      '8': 'I_SNS_OUT', '9': 'REF_OUT', '10': 'V_OUT_MON', '11': 'MOD_NTC_OUT', '12': 'MOD_OK_OUT',
      '13': 'PGND', '14': 'PGND', '15': 'TCO_1', '16': 'TCO_2'}
S.sym('J3', 'Connector_Generic', 'Conn_02x08_Odd_Even', 'SIGNAL 2x8 box header', 50.8, 76.2, 0, J3,
      fp='Connector_IDC:IDC-Header_2x08_P2.54mm_Vertical', stub=5.08,
      refpos=((52.07, 62.23, 0, ''), (52.07, 64.77, 0, '')),
      fields={'Spec': 'shrouded keyed box header 2x8 (IDC), polarized'})
S.text('J1 power: VIN x2 / PGND x2 (9 A/pin) -> 8.2 A cont., 12.3 A short\n'
       'J3 signal (keyed box header). pin 14 = PRESENT (PGND loop, main pull-up)\n'
       'AGND_S = reference for main-board ADC diff. input only\n'
       'I_SNS_OUT / REF_OUT / MOD_NTC_OUT scaled <= 2.4 V for 2.5 V VREFBUF', 15, 96, 1.27)
J2 = {'1': 'TEC_P', '2': 'TEC_P', '3': 'PGND', '4': 'PGND', '5': 'TCO_1', '6': 'TCO_2'}
S.sym('J2', 'Connector_Generic', 'Conn_02x03_Odd_Even', 'TEC 2x3 locking', 50.8, 124.46, 0, J2,
      fp='Connector_Molex:Molex_Mini-Fit_Jr_5566-06A_2x03_P4.20mm_Vertical', stub=5.08,
      refpos=((52.07, 114.3, 0, ''), (52.07, 116.84, 0, '')),
      fields={'Spec': 'Mini-Fit Jr 2x3, 9 A/pin'})
S.text('J2: 1,2 TEC+ / 3,4 TEC- (2S string)\n5,6 hot-block TCO 75 C, passed to main LS UVLO', 15, 137, 1.27)
R('R1', '10', 106.68, 40.64, 'AGND', 'AGND_S')
S.text('R1 blocks ground-loop\ncurrent in AGND_S pin\n(REVIEW_017 R-3)', 92, 52, 1.27)

# ------------------------------------------------------------------ 2. input / LDO / BIAS
row([('C', 'C1', '10u', 'VIN', 'PGND', dict(fp=F1210, spec='100 V X7R 1210')),
     ('C', 'C2', '10u', 'VIN', 'PGND', dict(fp=F1210, spec='100 V X7R 1210')),
     ('C', 'C3', '10u', 'VIN', 'PGND', dict(fp=F1210, spec='100 V X7R 1210')),
     ('C', 'C4', '10u', 'VIN', 'PGND', dict(fp=F1210, spec='100 V X7R 1210')),
     ('CP', 'C5', '100u', 'VIN', 'PGND', dict(spec='63 V hybrid polymer (damping)')),
     ('C', 'C6', '100n', 'VIN', 'PGND', dict(spec='100 V X7R, at U1 VIN pin'))], 137.16, 40.64, dx=12.7)
S.text('C1-C4 10u/100V X7R 1210, C5 100u/63V hybrid polymer', 136, 58, 1.27)
S.sym('U9', 'Regulator_Linear', 'LT3010', 'LT3010', 160.02, 93.98, 0,
      {'1': '+3V3_MOD', '2': 'LDO_ADJ', '3': None, '4': 'AGND', '5': 'VIN', '6': None, '7': None, '8': 'VIN', '9': 'AGND'},
      fp='Package_SO:MSOP-8-1EP_3x3mm_P0.65mm_EP1.68x1.88mm_ThermalVias',
      refpos=((160.02, 83.82, 0, ''), (160.02, 86.36, 0, '')), fields={'Spec': '80 V in, 50 mA LDO'})
R('R2', '16.2k', 185.42, 88.9, '+3V3_MOD', 'LDO_ADJ')
R('R3', '10k', 185.42, 121.92, 'LDO_ADJ', 'AGND')
C('C7', '1u', 142.24, 116.84, 'VIN', 'AGND', fp='Capacitor_SMD:C_1206_3216Metric', spec='100 V X7R')
C('C8', '2.2u', 198.12, 116.84, '+3V3_MOD', 'AGND')
S.text('U9 out = 1.275 V x (1 + R2/R3) = 3.34 V\nC7 1u/100V', 136, 132, 1.27)
S.sym('Q6', 'Transistor_FET', 'AO3401A', 'AO3401A', 243.84, 45.72, 0,
      {'1': 'BIAS_G', '2': '+12V_IN', '3': 'BIAS_SW'}, fp='Package_TO_SOT_SMD:SOT-23')
S.sym('D2', DEV, 'D_Schottky', 'BAT54', 256.54, 76.2, 90, {'1': 'BIAS', '2': 'BIAS_SW'}, fp='Diode_SMD:D_SOD-323')
R('R4', '10k', 223.52, 40.64, '+12V_IN', 'BIAS_G')
R('R5', '10k', 223.52, 73.66, 'BIAS_G', 'BIAS_EN_D')
S.sym('Q7', 'Transistor_FET', '2N7002', '2N7002', 223.52, 104.14, 0,
      {'1': '+3V3_MOD', '2': 'AGND', '3': 'BIAS_EN_D'}, fp='Package_TO_SOT_SMD:SOT-23')
C('C9', '1u', 256.54, 104.14, 'BIAS', 'PGND', spec='25 V X7R')
S.text('12 V BIAS reaches U1 only while module\nVIN is up (Q7 gate = 3V3_MOD). Q6 Vgs = -6 V.\n(REVIEW_017 R-4)', 210, 130, 1.27)

# ------------------------------------------------------------------ 3. power stage
FET = ('Transistor_FET', 'CSD18563Q5A')
FFP = 'Package_TO_SOT_SMD:TDSON-8-1'  # pads 1-3 S, 4 G, 5 D = symbol (REVIEW_018 T-1); check TI DQJ land
FSP = {'Spec': '60 V, Rds(on) <= 8 mOhm @ 6 V, Qg <= 20 nC'}
S.sym('Q1', *FET, 'CSD18563Q5A', 292.1, 50.8, 0, {'1': 'SW1', '2': 'SW1', '3': 'SW1', '4': 'G1', '5': 'VIN'}, fp=FFP, fields=FSP)
S.sym('Q2', *FET, 'CSD18563Q5A', 292.1, 101.6, 0, {'1': 'CS_P', '2': 'CS_P', '3': 'CS_P', '4': 'G2', '5': 'SW1'}, fp=FFP, fields=FSP)
S.sym('Q4', *FET, 'CSD18563Q5A', 391.16, 50.8, 0, {'1': 'SW2', '2': 'SW2', '3': 'SW2', '4': 'G4', '5': 'VOUT_INT'}, fp=FFP, fields=FSP)
S.sym('Q3', *FET, 'CSD18563Q5A', 391.16, 101.6, 0, {'1': 'CS_P', '2': 'CS_P', '3': 'CS_P', '4': 'G3', '5': 'SW2'}, fp=FFP, fields=FSP)
S.sym('L1', DEV, 'L', '15uH', 340.36, 66.04, 90, {'1': 'SW1', '2': 'SW2'}, fp='Inductor_SMD:L_Bourns_SRP1245A',
      refpos=((340.36, 60.5, 0, ''), (340.36, 71.5, 0, '')),
      fields={'Spec': 'Isat(-30%) >= 18 A, Irms >= 9 A, DCR <= 15 mOhm, alloy powder (no organic binder ageing)'})
S.sym('R6', DEV, 'R_Shunt', '10m', 342.9, 124.46, 0, {'1': 'CS_P', '2': 'CS_K', '3': 'CSG_K', '4': 'PGND'},
      fp='Resistor_SMD:R_Shunt_Vishay_WSK2512_6332Metric_T1.19mm', fields={'Spec': 'R_CS 1 W 4-terminal'},
      refpos=((337, 121, 0, 'right'), (337, 124, 0, 'right')))
C('C10', '100n', 320.04, 35.56, 'BOOT1', 'SW1', rot=90, spec='50 V')
for ref, a, b, x, y in [('R45', 'HDRV1', 'G1', 287.02, 27.94), ('R46', 'LDRV1', 'G2', 287.02, 78.74),
                        ('R48', 'HDRV2', 'G4', 378.46, 27.94), ('R47', 'LDRV2', 'G3', 378.46, 78.74)]:
    R(ref, '0', x, y, a, b, rot=90, spec='gate R, EMI tuning (T-8)')
S.sym('D4', DEV, 'D_Schottky', 'BAT46WJ', 320.04, 22.86, 180, {'1': 'BOOT1', '2': 'VCC'}, fp='Diode_SMD:D_SOD-323', refpos=((320.04, 18.5, 0, ''), (320.04, 27.3, 0, '')),
      fields={'Spec': '100 V Schottky, boot diode (LM5175 has none inside)'})
S.sym('D5', DEV, 'D_Schottky', 'BAT46WJ', 355.6, 22.86, 180, {'1': 'BOOT2', '2': 'VCC'}, fp='Diode_SMD:D_SOD-323', refpos=((355.6, 18.5, 0, ''), (355.6, 27.3, 0, '')),
      fields={'Spec': '100 V Schottky, boot diode'})
R('R49', '2.2', 314.96, 104.14, 'SW1', 'SNB1', fp='Resistor_SMD:R_1206_3216Metric', spec='DNP snubber', dnp=True)
C('C39', '1n', 314.96, 121.92, 'SNB1', 'PGND', fp='Capacitor_SMD:C_0805_2012Metric', spec='100 V C0G, DNP', dnp=True)
R('R50', '2.2', 365.76, 104.14, 'SW2', 'SNB2', fp='Resistor_SMD:R_1206_3216Metric', spec='DNP snubber', dnp=True)
C('C40', '1n', 365.76, 121.92, 'SNB2', 'PGND', fp='Capacitor_SMD:C_0805_2012Metric', spec='100 V C0G, DNP', dnp=True)
C('C11', '100n', 355.6, 35.56, 'BOOT2', 'SW2', rot=90, spec='50 V')
S.text('L1 15 uH Isat(-30%)>=18 A, DCR<=15 mOhm / Q1-Q4 60 V, Qg<=20 nC\nD4,D5 external boot diodes / R45-R48 gate 0R / R49-C40 snubber DNP', 276, 140, 1.27)

# ------------------------------------------------------------------ 4. output / sense
row([('C', 'C12', '10u', 'VOUT_INT', 'PGND', dict(fp=F1210, spec='50 V X7R 1210')),
     ('C', 'C13', '10u', 'VOUT_INT', 'PGND', dict(fp=F1210, spec='50 V X7R 1210')),
     ('C', 'C14', '10u', 'VOUT_INT', 'PGND', dict(fp=F1210, spec='50 V X7R 1210')),
     ('C', 'C15', '10u', 'VOUT_INT', 'PGND', dict(fp=F1210, spec='50 V X7R 1210')),
     ('CP', 'C16', '100u', 'VOUT_INT', 'PGND', dict(spec='50 V polymer, ripple >= 1.9 A rms')),
     ('CP', 'C17', '100u', 'VOUT_INT', 'PGND', dict(spec='50 V polymer, ripple >= 1.9 A rms'))], 434.34, 40.64, dx=12.7)
S.text('C12-C15 10u/50V X7R 1210, C16-C17 100u/50V polymer', 432, 58, 1.27)
S.sym('R7', DEV, 'R_Shunt', '8m', 444.5, 96.52, 0,
      {'1': 'VOUT_INT', '2': 'ISNS_P', '3': 'ISNS_N', '4': 'VOUT'},
      fp='Resistor_SMD:R_Shunt_Vishay_WSK2512_6332Metric_T1.19mm', fields={'Spec': 'R_ISNS 1 W 4-terminal'},
      refpos=((439, 93, 0, 'right'), (439, 96, 0, 'right')))
S.sym('U3', 'Amplifier_Current', 'INA240A1PW', 'INA240A1', 497.84, 99.06, 0,
      {'1': 'AGND', '2': 'ISNS_P', '3': 'ISNS_N', '4': 'AGND', '5': '+3V3_MOD', '6': 'AGND', '7': '+3V3_MOD', '8': 'I_SNS'})
C('C18', '100n', 520.7, 124.46, '+3V3_MOD', 'AGND')
R('R8', '4.32k', 533.4, 99.06, 'I_SNS', 'I_SNS_OUT', rot=90, spec='0.1 %')
R('R38', '10k', 548.64, 116.84, 'I_SNS_OUT', 'AGND', spec='0.1 %')
C('C19', '1n', 561.34, 116.84, 'I_SNS_OUT', 'AGND')
R('R39', '18.7k', 535.94, 81.28, '+3V3_MOD', 'REF_OUT', spec='0.1 %')
R('R40', '10k', 548.64, 81.28, 'REF_OUT', 'AGND', spec='0.1 %')
C('C37', '100n', 561.34, 81.28, 'REF_OUT', 'AGND')
S.sym('FB1', DEV, 'FerriteBead', 'bead', 566.42, 33.02, 90, {'1': 'VOUT', '2': 'TEC_P'},
      fp='Inductor_SMD:L_1812_4532Metric', refpos=((566.42, 27.5, 0, ''), (566.42, 38.5, 0, '')), dnp=True,
      fields={'Spec': 'DNP; power bead >= 10 A if EMI needs it (T-6)'})
R('R42', '0', 566.42, 48.26, 'VOUT', 'TEC_P', rot=90, fp='Resistor_SMD:R_2512_6332Metric', spec='0 Ohm jumper >= 10 A, fitted')
C('C20', '1u', 571.5, 66.04, 'TEC_P', 'PGND', fp='Capacitor_SMD:C_1206_3216Metric', spec='50 V, EMI option', dnp=True)
S.text('I_SNS = VS/2 + 0.16 V/A (local, comparators)\n'
       'I_SNS_OUT = 0.698 x I_SNS, REF_OUT = 0.348 x 3V3_MOD\n'
       'main ADC: differential I_SNS_OUT - REF_OUT, zero-cal at EN low (T-3)', 430, 136, 1.27)

# ------------------------------------------------------------------ 5. LM5175
U1 = {'1': 'EN', '2': 'VIN', '3': 'VIN', '4': 'MODE', '5': 'AGND', '6': 'RT_SYNC', '7': 'SLOPE', '8': 'SS', '9': 'COMP',
      '10': 'AGND', '11': 'FB', '12': 'VOUT_INT', '13': 'ISNS_N', '14': 'ISNS_P', '15': 'CSG_K', '16': 'CS_K', '17': 'PGOOD',
      '18': 'SW2', '19': 'HDRV2', '20': 'BOOT2', '21': 'LDRV2', '22': 'PGND', '23': 'VCC', '24': 'BIAS', '25': 'LDRV1',
      '26': 'BOOT1', '27': 'HDRV1', '28': 'SW1', '29': 'AGND'}
S.sym('U1', 'Regulator_Switching', 'LM5175PWP', 'LM5175PWP', 96.52, 233.68, 0, U1, stub=5.08)
row([('R', 'R9', '49.9k', 'MODE', 'AGND', dict(spec='1 %, MODE = DCM + hiccup')),
     ('R', 'R10', '150k', 'RT_SYNC', 'AGND', dict(spec='1 %, f = 1/(RT x 37 pF + 200 ns) = 174 kHz')),
     ('C', 'C21', '220p*', 'SLOPE', 'AGND', dict(spec='C0G')),
     ('C', 'C22', '68n', 'SS', 'AGND', dict(spec='X7R, t_SS 10.9 ms')),
     ('R', 'R11', '549', 'COMP', 'COMP_RC', dict(spec='1 %')),
     ('C', 'C23', '330n', 'COMP_RC', 'AGND', dict(spec='X7R')),
     ('C', 'C24', '2.7n', 'COMP', 'AGND', dict(spec='C0G'))], 22.86, 297.18, dx=15.24)
R('R12', '1k', 25.4, 175.26, 'SYNC_IN', 'SYNC_A', rot=90)
R('R41', '3.3k', 38.1, 190.5, 'SYNC_A', 'AGND', spec='attenuate to ~2.5 Vpp*')
C('C38', '100p*', 55.88, 175.26, 'SYNC_A', 'RT_SYNC', rot=90, spec='C0G, AC coupling (datasheet Fig. 22)')
row([('R', 'R13', '100k', 'VOUT', 'FB', dict(spec='0.1 % 25 ppm')),
     ('R', 'R14', '66.5k', 'FB', 'AGND', dict(spec='0.1 % 25 ppm')),
     ('R', 'R15', '10k', '+3V3_MOD', 'PGOOD')], 142.24, 297.18, dx=15.24)
row([('C', 'C25', '1u', 'VCC', 'PGND', dict(spec='16 V X7R')),
     ('C', 'C26', '10n', 'FB', 'AGND', dict(spec='DNP, FB noise option', dnp=True))], 142.24, 248.92, dx=15.24)
S.sym('NT1', DEV, 'NetTie_2', 'NetTie', 167.64, 175.26, 0, {'1': 'AGND', '2': 'PGND'},
      fp='NetTie:NetTie-2_SMD_Pad0.5mm', refpos=((167.64, 171, 0, ''), (167.64, 179.5, 0, '')))
S.text('NT1: AGND-PGND single point at U1 PowerPAD', 140, 183, 1.27)
S.text('MODE 49.9k = DCM + hiccup, DITH -> AGND (datasheet)\nRT 150k -> 174 kHz; SYNC 200 kHz AC-coupled\nRT/SYNC pin <= 3.3 V peak: confirm R12/R41/C38*\nVOSNS -> output cap, VISNS -> input cap\nVOUT = 0.8 (1 + R13/R14) + Isink x R13\n      = 2.0 ... 28.3 V\nComp R11/C23/C24 fc ~4 kHz; SLOPE* to confirm', 140, 196, 1.27)

# ------------------------------------------------------------------ 6. EN / blanking / V_SET sink
R('R16', '10k', 228.6, 170.18, 'EN_IN', 'EN', rot=90)
R('R17', '100k', 246.38, 182.88, 'EN', 'AGND')
C('C27', '100p', 259.08, 182.88, 'EN', 'AGND')
S.sym('D1', DEV, 'D_Schottky', 'BAT54', 289.56, 170.18, 0, {'1': 'FLT_N', '2': 'EN'}, fp='Diode_SMD:D_SOD-323')
S.text('R16 lets local faults (D1) win over main EN (R-2)', 272, 176, 1.27)
R('R18', '100k', 228.6, 208.28, 'EN', 'EN_RC', rot=90)
S.sym('D3', DEV, 'D_Schottky', 'BAT54', 228.6, 218.44, 0, {'1': 'EN', '2': 'EN_RC'}, fp='Diode_SMD:D_SOD-323')
C('C28', '330n', 246.38, 223.52, 'EN_RC', 'AGND')
S.sym('U10', '74xGxx', '74LVC1G14', '74LVC1G14', 287.02, 210.82, 0,
      {'1': None, '2': 'EN_RC', '3': 'AGND', '4': 'BLANK', '5': '+3V3_MOD'}, fp='Package_TO_SOT_SMD:SOT-23-5')
C('C29', '100n', 320.04, 223.52, '+3V3_MOD', 'AGND')
S.text('BLANK = high while EN low and ~26 ms after EN\n(R18 x C28, D3 = fast reset)', 272, 236, 1.27)
R('R19', '90.9k', 228.6, 254.0, 'V_SET_IN', 'VSET_DIV', rot=90, spec='0.1 %')
R('R20', '10k', 246.38, 269.24, 'VSET_DIV', 'AGND', spec='0.1 %')
C('C30', '100n', 259.08, 269.24, 'VSET_DIV', 'AGND')
S.sym('Q8', 'Transistor_FET', '2N7002', '2N7002', 233.68, 297.18, 0,
      {'1': 'BLANK', '2': 'AGND', '3': 'VSET_DIV'}, fp='Package_TO_SOT_SMD:SOT-23')
S.sym('U2', 'Amplifier_Operational', 'TLV9001IDCK', 'TLV9001', 287.02, 266.7, 0,
      {'1': 'VSET_DIV', '2': 'AGND', '3': 'VSET_E', '4': 'VSET_DRV', '5': '+3V3_MOD'})
R('R21', '10k', 312.42, 254.0, 'VSET_DRV', 'VSET_B', rot=90)
S.sym('Q5', 'Transistor_BJT', 'Q_NPN_BEC', 'MMBT3904', 330.2, 266.7, 0,
      {'1': 'VSET_B', '2': 'VSET_E', '3': 'FB'}, fp='Package_TO_SOT_SMD:SOT-23')
R('R22', '1.24k', 330.2, 299.72, 'VSET_E', 'AGND', spec='0.1 % 25 ppm')
C('C31', '100n', 309.88, 299.72, '+3V3_MOD', 'AGND')
S.text('Isink = (V_SET/10)/R22 = 0...266 uA (6.4 mV/LSB)\nV_SET open / DAC Hi-Z / U2 unpowered -> 2.0 V min\nQ8 forces 0 during BLANK (REVIEW_017 S-5)\nR21 limits B-C injection; Q5 next to U1 FB pin',
       214, 312, 1.27)

# ------------------------------------------------------------------ 7. comparators / MOD_OK / NTC
row([('R', 'R23', '140k', 'VOUT', 'OVP_S', dict(spec='0.1 %')),
     ('R', 'R24', '10k', 'OVP_S', 'AGND', dict(spec='0.1 %')),
     ('C', 'C32', '1n', 'OVP_S', 'AGND'),
     ('R', 'R25', '120k', 'VOUT', 'V_OUT_MON', dict(spec='0.1 %')),
     ('R', 'R26', '10k', 'V_OUT_MON', 'AGND', dict(spec='0.1 %')),
     ('C', 'C33', '10n', 'V_OUT_MON', 'AGND')], 360.68, 180.34, dx=12.7)
S.text('OVP: VOUT/15, trip 30 V    V_OUT_MON: VOUT/13 (28.3 V -> 2.18 V, passive)', 356, 196, 1.27)
row([('R', 'R27', '6.49k', '+3V3_MOD', 'TH_OVP', dict(spec='0.1 %')),
     ('R', 'R28', '10k', 'TH_OVP', 'AGND', dict(spec='0.1 %')),
     ('R', 'R29', '2.67k', '+3V3_MOD', 'TH_OC', dict(spec='0.1 %')),
     ('R', 'R30', '10k', 'TH_OC', 'AGND', dict(spec='0.1 %')),
     ('R', 'R31', '10.2k', '+3V3_MOD', 'TH_NEG', dict(spec='0.1 %')),
     ('R', 'R32', '9.76k', 'TH_NEG', 'AGND', dict(spec='0.1 %')),
     ('R', 'R33', '107k', '+3V3_MOD', 'TH_OT'),
     ('R', 'R34', '10k', 'TH_OT', 'AGND'),
     ('R', 'R35', '10k', '+3V3_MOD', 'MOD_NTC')], 360.68, 226.06, dx=12.7)
S.sym('TH1', DEV, 'Thermistor_NTC', '10k B3950', 474.98, 226.06, 0, {'1': 'MOD_NTC', '2': 'AGND'},
      fp='Resistor_SMD:R_0603_1608Metric', fields={'Spec': 'place next to Q1-Q4 / L1'})
S.text('Thresholds ratiometric to 3V3_MOD (same as INA240 mid-supply):\nOVP 30.4 V / OC 6.04 A / NEG -0.23 A / OT 0.285 V (~90 C)', 356, 243, 1.27)
CMP = ('Comparator', 'TLV7041DBV')
for i, (ref, p, m, nm) in enumerate([('U4', 'TH_OVP', 'OVP_S', 'OVP'), ('U5', 'TH_OC', 'I_SNS', 'OC'),
                                     ('U6', 'I_SNS', 'TH_NEG', 'NEG'), ('U7', 'MOD_NTC', 'TH_OT', 'OT')]):
    S.sym(ref, *CMP, f'TLV7041 {nm}', 513.08 + (i % 2) * 45.72, 180.34 + (i // 2) * 30.48,
          0, {'1': 'FLT_N', '2': 'AGND', '3': p, '4': m, '5': '+3V3_MOD'}, fields={'Spec': 'open-drain, RRI'})
R('R36', '10k', 497.84, 238.76, '+3V3_MOD', 'FLT_N')
R('R43', '4.7M', 523.24, 238.76, 'TH_OVP', 'FLT_N', spec='DNP hysteresis option (T-7)', dnp=True)
R('R44', '4.7M', 535.94, 238.76, 'MOD_NTC', 'FLT_N', spec='DNP hysteresis option (T-7)', dnp=True)
R('R51', '43.2k', 538.48, 271.78, 'MOD_NTC', 'MOD_NTC_OUT', rot=90, spec='0.1 %')
R('R52', '100k', 556.26, 302.26, 'MOD_NTC_OUT', 'AGND', spec='0.1 %')
C('C41', '100n', 568.96, 302.26, 'MOD_NTC_OUT', 'AGND')
C('C34', '100n', 548.64, 238.76, '+3V3_MOD', 'AGND')
S.sym('U11', '74xGxx', '74LVC1G32', '74LVC1G32', 403.86, 289.56, 0,
      {'1': 'BLANK', '2': 'PGOOD', '3': 'AGND', '4': 'PG_OK', '5': '+3V3_MOD'}, fp='Package_TO_SOT_SMD:SOT-23-5')
S.sym('U8', '74xGxx', '74LVC1G08', '74LVC1G08', 462.28, 289.56, 0,
      {'1': 'PG_OK', '2': 'FLT_N', '3': 'AGND', '4': 'MOD_OK', '5': '+3V3_MOD'}, fp='Package_TO_SOT_SMD:SOT-23-5')
R('R37', '100', 500.38, 289.56, 'MOD_OK', 'MOD_OK_OUT', rot=90)
C('C35', '100n', 523.24, 294.64, '+3V3_MOD', 'AGND')
C('C36', '100n', 535.94, 294.64, '+3V3_MOD', 'AGND')
S.text('FLT_N: 4 open-drain outputs wired-AND, low = fault -> D1 pulls EN low (no MCU involved)\n'
       'MOD_OK = FLT_N AND (BLANK OR PGOOD): PGOOD low during start-up blanking is not a fault (REVIEW_017 R-1)\n'
       'MOD_OK push-pull high = OK; module unpowered -> low (main board pull-down)', 356, 310, 1.27)

# ------------------------------------------------------------------ power flags (in frame 1)
for i, n in enumerate(['VIN', 'PGND', 'AGND', 'VCC', '+12V_IN']):
    S.pwrflag(n, 86.36 + (i % 3) * 12.7, 112 + (i // 3) * 20)

# ------------------------------------------------------------------ 8. notes
S.text(
 '1. Values marked * (SLOPE, SYNC network) from LM5175 datasheet / TI quickstart. Compensation R11/C23/C24: SIMPLIS check at VIN 18/24/30 V x VOUT 2/17/28 V, PM >= 45 deg, incl. start-up.\n'
 '2. Main board must: qualify MOD_OK with its own delayed EN_A (module unpowered = low); treat PRESENT as separate fault; drive LM5175 EN = EN_A AND module-LS PGD (REVIEW_017 R-1, R-7).\n'
 '3. Firmware: EN low -> set V_SET to measured Seebeck level -> EN -> wait BLANK release (~26 ms) -> ramp. Idle string: EN must stay low (2.0 V min output is not off).\n'
 '4. Layout: AGND-PGND only at NT1 (U1 PowerPAD); Q5, R13, R14, C26 at U1 FB pin; Kelvin traces for R6 and R7; minimum SW1/SW2 area; 4 layers, thermal vias under Q1-Q4 and L1.\n'
 '5. Every part on VIN rated >= 60 V (input TVS clamp 53 V, REVIEW_017 S-7): C1-C7, U9, Q1-Q4. Output side (VOUT_INT, VOUT, TEC_P) >= 35 V -> 50 V parts used.\n'
 '6. U7 cannot detect an open NTC: main ADC flags MOD_NTC_OUT ~2.33 V as open; ~0 V when module unpowered -> qualify by module power. R51/R52 load NTC (143k).',
 15, 343, 1.5)

S.write('tec_module/tec_module.kicad_sch')
json.dump(S.nets, open('tec_module/netlist_intent.json', 'w'), indent=1, ensure_ascii=False)
print('parts', len([p for p in S.parts if not p[0].startswith('#')]), 'nets', len(S.nets))

from schgen import check_pads
_e = check_pads(S)
print('pad check:', 'OK' if not _e else _e)
