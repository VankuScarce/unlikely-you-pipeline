"""Full 154-shot list for 'Could You Disappear Completely in 2026?' anchored to spoken words in timeline.json.
Never holds a static framing > 6s; every shot has 2.5D parallax camera motion + acting figure / plate fx / illus."""
import math, os, sys
from pathlib import Path

R = Path(__file__).resolve().parent
sys.path.insert(0, str(R))
import engine as E
from engine import (
    Shot, Fig, T, TE, TOTAL, RIM_MOON, RIM_CYAN, RIM_WARM, RIM_DAWN, RIM_NEON,
    IMPULSES, HUD_DAY, HUD_PINGS, HUD_SPIN, clamp, ease,
)
import fx as FX
import poses as PO


class IL(Shot):
    def __init__(s, t0, scene, cue=None, tin='cut', hud=True, grade=None, name=''):
        super().__init__(t0, '', {'z': 1}, tin=tin, hud=hud, grade=grade, name=name or scene)
        s.custom = 'illus'
        s.scene = scene
        s.cue = cue


def C(z=1.0, tx=0.0, ty=0.0, dolly=0.0, rot=0.0, cx=0.5, cy=0.5, par=1.0, **kw):
    return dict(z=z, tx=tx, ty=ty, dolly=dolly, rot=rot, cx=cx, cy=cy, par=par, **kw)


def path(x0, x1, y0, y1, t0, t1, cy=0):
    def fx(t, u):
        k = clamp((t - t0) / max(t1 - t0, 1e-6))
        return x0 + (x1 - x0) * k
    def fy(t, u):
        k = clamp((t - t0) / max(t1 - t0, 1e-6))
        return y0 + (y1 - y0) * k - cy * math.sin(k * math.pi)
    return fx, fy


# ------------------------------------------------------------------ HUD timeline: DAY N · HH:MM + N PINGS
HUD_DAY[:] = [
    (0.0, 14, 23 * 60 + 42),
    (51.4, 14, 23 * 60 + 43),
    (53.4, 1, 6 * 60 + 0),
    (T('s05', 'bus'), 1, 8 * 60 + 15),
    (T('s09'), 1, 14 * 60 + 20),
    (T('s12'), 2, 10 * 60 + 40),
    (T('s18'), 2, 16 * 60 + 10),
    (T('s20'), 3, 13 * 60 + 5),
    (T('s25'), 3, 19 * 60 + 40),
    (T('s29'), 6, 17 * 60 + 20),
    (T('s33'), 6, 17 * 60 + 35),
    (T('s38'), 11, 11 * 60 + 15),
    (T('s43'), 12, 7 * 60 + 45),
    (T('s47'), 14, 23 * 60 + 42),
    (T('s52'), 14, 23 * 60 + 54),
    (T('s55'), 15, 0 * 60 + 12),
    (T('s60'), 15, 7 * 60 + 0),
    (T('s66'), 15, 7 * 60 + 15),
]

HUD_PINGS[:] = [
    (0.0, 0),
    (53.4, 0),
    (T('s04', 'whispering'), 1),
    (T('s12', 'camera'), 2),
    (T('s16', '50'), 3),
    (T('s21', 'Silence'), 4),
    (T('s27', 'stitch'), 5),
    (T('s32', 'match'), 6),
    (T('s34', '50'), 7),
    (T('s41', 'scanner'), 8),
    (T('s57', 'defeated'), 9),
    (T('s60', 'postmark'), 10),
]

REW0 = TE('o08') + 0.15
REW1 = T('s01') - 0.15
HUD_SPIN[:] = [(REW0, REW1)]

RAIN_NIGHT = FX.rain_streaks(0.32, -0.22, n=78, seed=11)
RAIN_HEAVY = FX.rain_streaks(0.42, -0.26, n=105, seed=29)
DINER_GLOW = FX.glow_pulse((65, 385, 570, 665), 0.12, 1.1, 0.55)
NEON_FLICK = FX.flicker((420, 255), 110, (0.20, 0.24, 0.96), 0.18, 1.4)
ATTIC_RAIN = FX.window_rain((980, 190, 1440, 600), n=20, seed=7)
SCREEN_GLOW = FX.glow_pulse((840, 490, 1060, 640), 0.16, 1.8, 0.45)

SH = []
def S(*args, **kwargs):
    sh = Shot(*args, **kwargs)
    SH.append(sh)
    return sh


def S_IL(*args, **kwargs):
    sh = IL(*args, **kwargs)
    SH.append(sh)
    return sh


def _rewind(t0):
    sh = Shot(t0, 'harbor_headlights', C(), hud=True, name='rewind')
    sh.custom = 'rewind'
    SH.append(sh)
    return sh


# ======================= COLD OPEN (o01 .. o08) -> also 9:16 Teaser Short =======================
t_co0 = 0.0
px, py = path(1680, 1180, 742, 742, 0.0, 4.8)
S(0.0, 'harbor_street_rain', [(0, C(z=1.08, cx=0.66, cy=0.58)), (1, C(z=1.22, cx=0.58, cy=0.60, tx=-45, dolly=0.14))],
  [Fig(px, py, 0.28, lambda t, u: PO.coat_collar(t, 0.85), face=-1, rim=RIM_CYAN)],
  pre=[DINER_GLOW], post=[RAIN_NIGHT], tin='black', name='o01_harbor_walk')

S(T('o01', 'town'), 'harbor_alley_pole', [(0, C(z=1.18, cx=0.44, cy=0.54, tx=20)), (1, C(z=1.05, cx=0.52, cy=0.56, tx=-35, dolly=-0.08))],
  [Fig(1080, 745, 0.30, lambda t, u: PO.walk(t, 0.78), face=-1, rim=RIM_MOON)],
  pre=[FX.ir_led_blink((385, 360), pulses=(T('o06', 'blinks'),))], post=[RAIN_NIGHT], name='o01b_alley_wide')

S(T('o02'), 'harbor_street_rain', [(0, C(z=1.26, cx=0.38, cy=0.62)), (1, C(z=1.38, cx=0.28, cy=0.63, dolly=0.16))],
  [Fig(*path(1050, 720, 742, 742, T('o02'), T('o03')), 0.30, lambda t, u: PO.walk(t, 0.90), face=-1, rim=RIM_WARM)],
  pre=[DINER_GLOW], post=[RAIN_NIGHT], tin='whip', name='o02_prove_title')

S(T('o03'), 'diner_counter', [(0, C(z=1.12, cx=0.35, cy=0.58, tx=-25)), (1, C(z=1.28, cx=0.45, cy=0.55, tx=30, dolly=0.14))],
  [Fig(520, 940, 0.44, lambda t, u: PO.look(t, up=0.1), face=1, rim=RIM_WARM)],
  pre=[FX.window_rain((80, 140, 920, 610))], name='o03_no_phone')

S(T('o04'), 'diner_counter', [(0, C(z=1.30, cx=0.50, cy=0.56)), (1, C(z=1.42, cx=0.56, cy=0.55, tx=35, dolly=0.12))],
  [Fig(740, 935, 0.44, lambda t, u: PO.count_cash(t), face=1, rim=RIM_WARM)],
  pre=[FX.window_rain((80, 140, 920, 610)), FX.steam((1065, 578), 180, 26, 0.42)], name='o04_buy_coffee')

S(T('o05'), 'harbor_street_rain', [(0, C(z=1.18, cx=0.32, cy=0.60)), (1, C(z=1.08, cx=0.54, cy=0.56, tx=55))],
  [Fig(*path(540, 880, 742, 742, T('o05'), T('o06')), 0.29, lambda t, u: PO.coat_collar(t, 0.8), face=1, rim=RIM_WARM)],
  pre=[DINER_GLOW], post=[RAIN_HEAVY], tin='whip', name='o05_step_out')

S(T('o06'), 'harbor_alley_pole', [(0, C(z=1.45, cx=0.28, cy=0.40)), (1, C(z=1.68, cx=0.24, cy=0.36, dolly=0.22))],
  [], pre=[FX.ir_led_blink((385, 360), r=24, pulses=(T('o06', 'blinks'), T('o06', 'light')))],
  post=[RAIN_HEAVY], tin='cut', name='o06_pole_blink')
IMPULSES.append((T('o06', 'blinks'), 0.22))

S(T('o07'), 'harbor_headlights', [(0, C(z=1.06, cx=0.50, cy=0.56)), (1, C(z=1.28, cx=0.50, cy=0.58, dolly=0.20))],
  [], pre=[FX.headlight_sweep((880, 698), (1030, 698), T('o07'), TE('o07'), 210)],
  post=[RAIN_HEAVY], tin='flash', name='o07_headlights')

S(T('o08'), 'harbor_headlights', [(0, C(z=1.22, cx=0.54, cy=0.60)), (1, C(z=1.40, cx=0.60, cy=0.62, tx=-35, dolly=0.16))],
  [Fig(1360, 915, 0.36, lambda t, u: PO.coat_collar(t, 0.82), face=-1, rim=RIM_CYAN)],
  pre=[FX.headlight_sweep((880, 698), (1030, 698), T('o07'), TE('o08'), 230)],
  post=[RAIN_HEAVY], name='o08_sedan_slows')

_rewind(REW0)

# ======================= SECTION 1: 2010 PLAYBOOK (s01 .. s10) =======================
S(T('s01'), 'apt_kitchen_morning', [(0, C(z=1.04, cx=0.48, cy=0.54)), (1, C(z=1.14, cx=0.52, cy=0.54, dolly=0.10))],
  [Fig(560, 925, 0.42, lambda t, u: PO.stand(t), face=1, rim=RIM_DAWN)],
  tin='black', name='s01_dawn_apt')

S(T('s02'), 'apt_kitchen_morning', [(0, C(z=1.42, cx=0.66, cy=0.58)), (1, C(z=1.58, cx=0.72, cy=0.58, tx=40, dolly=0.14))],
  [Fig(740, 920, 0.44, lambda t, u: PO.reach(t, k=0.7), face=1, rim=RIM_WARM)],
  name='s02_leave_wallet')

S(T('s03'), 'apt_hallway_door', [(0, C(z=1.08, cx=0.45, cy=0.55)), (1, C(z=1.22, cx=0.50, cy=0.54, dolly=0.12))],
  [Fig(680, 940, 0.44, lambda t, u: PO.hands_look(t), face=1, rim=RIM_DAWN)],
  name='s03_shut_down')

S(T('s04'), 'transit_concourse', [(0, C(z=1.12, cx=0.46, cy=0.58)), (1, C(z=1.26, cx=0.56, cy=0.58, tx=45, dolly=0.12))],
  [Fig(*path(420, 740, 880, 880, T('s04'), TE('s04')), 0.31, lambda t, u: PO.walk(t, 0.85), face=1, rim=RIM_CYAN)],
  pre=[FX.glow_pulse((650, 250, 1270, 410), 0.14, 1.5, 0.4)], name='s04_ble_whisper')

S(T('s05'), 'bus_station_bin', [(0, C(z=1.08, cx=0.52, cy=0.56)), (1, C(z=1.22, cx=0.66, cy=0.52, tx=55, dolly=0.14))],
  [Fig(980, 835, 0.34, lambda t, u: PO.drop_item(u, t), face=1, rim=RIM_DAWN)],
  tin='whip', name='s05_bus_pocket')

S(T('s05', 'watched'), 'highway_bus_away', [(0, C(z=1.06, cx=0.52, cy=0.56)), (1, C(z=1.24, cx=0.54, cy=0.52, dolly=0.18))],
  [Fig(390, 955, 0.38, lambda t, u: PO.look(t, up=0.05), face=1, rim=RIM_DAWN)],
  pre=[FX.glow_pulse((960, 610, 1140, 690), 0.18, 2.0, 0.4)], name='s05b_bus_away')

S(T('s06'), 'apt_hallway_door', [(0, C(z=1.18, cx=0.44, cy=0.56)), (1, C(z=1.30, cx=0.48, cy=0.56, dolly=0.12))],
  [Fig(760, 945, 0.44, lambda t, u: PO.count_cash(t), face=1, rim=RIM_WARM)],
  name='s06_cash_4200')

S(T('s06', 'federal'), 'leasing_glass_desk', [(0, C(z=1.12, cx=0.56, cy=0.56)), (1, C(z=1.28, cx=0.64, cy=0.54, tx=40, dolly=0.14))],
  [Fig(720, 935, 0.41, lambda t, u: PO.stand(t), face=1, rim=RIM_CYAN)],
  pre=[FX.glow_pulse((1230, 500, 1420, 635), 0.18, 1.8, 0.45)], name='s06b_bank_ctr')

S(T('s07'), 'bus_station_bin', [(0, C(z=1.15, cx=0.46, cy=0.58)), (1, C(z=1.28, cx=0.52, cy=0.58, tx=35))],
  [Fig(*path(420, 680, 845, 845, T('s07'), T('s08')), 0.34, lambda t, u: PO.walk(t, 0.9), face=1, rim=RIM_DAWN)],
  name='s07_no_trail')

S(T('s08'), 'highway_bus_away', [(0, C(z=1.12, cx=0.48, cy=0.54)), (1, C(z=1.24, cx=0.52, cy=0.50, dolly=0.14))],
  [Fig(440, 955, 0.38, lambda t, u: PO.stand(t), face=1, rim=RIM_DAWN)],
  name='s08_ghost_by_noon')

S(T('s09'), 'gravel_lot_car', [(0, C(z=1.06, cx=0.55, cy=0.54)), (1, C(z=1.20, cx=0.60, cy=0.54, tx=-30, dolly=0.14))],
  [Fig(*path(420, 740, 865, 865, T('s09'), T('s10')), 0.31, lambda t, u: PO.walk(t, 0.85), face=1, rim=RIM_MOON)],
  tin='whip', name='s09_gravel_lot')

S(T('s10'), 'gravel_lot_car', [(0, C(z=1.22, cx=0.62, cy=0.56)), (1, C(z=1.35, cx=0.66, cy=0.56, dolly=0.12))],
  [Fig(890, 845, 0.31, lambda t, u: PO.reach(t, 0.8), face=1, rim=RIM_MOON)],
  name='s10_buy_2010_car')

# ======================= SECTION 2: THE CAR TRAP (s11 .. s19) =======================
S(T('s11'), 'car_interior_dash', [(0, C(z=1.06, cx=0.50, cy=0.52)), (1, C(z=1.18, cx=0.50, cy=0.48, dolly=0.12))],
  [], pre=[FX.headlight_sweep((540, 790), (740, 790), T('s11'), TE('s11'), 110)],
  tin='whip', name='s11_analog_dash')

S(T('s11', 'headlights'), 'county_pole_cam', [(0, C(z=1.04, cx=0.45, cy=0.55)), (1, C(z=1.16, cx=0.52, cy=0.54, dolly=0.10))],
  [], name='s11b_country_road')

S(T('s12'), 'county_pole_cam', [(0, C(z=1.18, cx=0.62, cy=0.50)), (1, C(z=1.48, cx=0.74, cy=0.46, dolly=0.22))],
  [], pre=[FX.ir_led_blink((1536, 519), r=20, pulses=(T('s12', 'camera'), TE('s12')))],
  tin='cut', name='s12_solar_pole_cam')
IMPULSES.append((T('s12', 'camera'), 0.20))

S(T('s13'), 'gravel_lot_car', [(0, C(z=1.36, cx=0.66, cy=0.58)), (1, C(z=1.52, cx=0.68, cy=0.56, dolly=0.16))],
  [], tin='flash', name='s13_alpr_fingerprint')

S(T('s14'), 'car_interior_dash', [(0, C(z=1.12, cx=0.48, cy=0.56)), (1, C(z=1.24, cx=0.48, cy=0.58, dolly=0.12))],
  [], name='s14_four_transmitters')

S_IL(T('s15'), 'tpms_car', tin='cut', name='s15_illus_tpms_1')
S_IL(T('s16', '50'), 'tpms_car', tin='cut', name='s16_illus_tpms_2')

S(T('s17'), 'county_pole_cam', [(0, C(z=1.32, cx=0.70, cy=0.50)), (1, C(z=1.48, cx=0.76, cy=0.48, dolly=0.16))],
  [], pre=[FX.ir_led_blink((1536, 519), r=22, period=1.0)], name='s17_barcode_rubber')

S(T('s18'), 'trailhead_woods', [(0, C(z=1.06, cx=0.42, cy=0.56)), (1, C(z=1.20, cx=0.56, cy=0.56, tx=-45, dolly=0.12))],
  [Fig(*path(620, 960, 880, 880, T('s18'), TE('s18')), 0.30, lambda t, u: PO.walk(t, 0.9), face=1, rim=RIM_DAWN)],
  tin='whip', name='s18_ditch_car_trail')

S(T('s18', 'walking'), 'trailhead_woods', [(0, C(z=1.22, cx=0.64, cy=0.55)), (1, C(z=1.36, cx=0.74, cy=0.52, dolly=0.15))],
  [Fig(*path(1120, 1460, 855, 800, T('s18', 'walking'), T('s19')), 0.27, lambda t, u: PO.walk(t, 0.95), face=1, rim=RIM_DAWN)],
  name='s18b_walk_woods')

S(T('s19'), 'bus_station_bin', [(0, C(z=1.12, cx=0.58, cy=0.56)), (1, C(z=1.25, cx=0.68, cy=0.54, tx=40))],
  [Fig(*path(920, 1150, 830, 830, T('s19'), T('s19', 'slump')), 0.33, lambda t, u: PO.walk(t, 0.85), face=1, rim=RIM_DAWN)],
  name='s19_regional_bus_board')

S(T('s19', 'slump'), 'regional_bus_back', [(0, C(z=1.06, cx=0.50, cy=0.52)), (1, C(z=1.20, cx=0.50, cy=0.50, dolly=0.12))],
  [Fig(940, 905, 0.37, lambda t, u: PO.sit_hug(t, 0.3), face=1, rim=RIM_CYAN)],
  name='s19b_bus_slump')

# ======================= SECTION 3: 1/3 TWIST — SILENCE IS A SIGNAL (s20 .. s28) =======================
S(T('s20'), 'diner_booths_day', [(0, C(z=1.08, cx=0.45, cy=0.55)), (1, C(z=1.20, cx=0.50, cy=0.55, dolly=0.10))],
  [Fig(960, 955, 0.44, lambda t, u: PO.stand(t), face=-1, rim=RIM_WARM)],
  pre=[FX.steam((554, 665), 160, 24, 0.35)], tin='black', name='s20_day3_diner')

S(T('s21'), 'city_brokers_tower', [(0, C(z=1.04, cx=0.50, cy=0.50)), (1, C(z=1.22, cx=0.50, cy=0.54, dolly=0.18))],
  [Fig(920, 920, 0.28, lambda t, u: PO.stand(t), face=1, rim=RIM_CYAN)],
  post=[RAIN_NIGHT], tin='black', name='s21_twist_silence_signal')
IMPULSES.append((T('s21', 'Silence'), 0.26))

S(T('s22'), 'apt_kitchen_morning', [(0, C(z=1.24, cx=0.62, cy=0.56)), (1, C(z=1.38, cx=0.68, cy=0.56, dolly=0.12))],
  [], tin='whip', name='s22_rent_bounced')

S(T('s23'), 'bus_seat_phone', [(0, C(z=1.08, cx=0.50, cy=0.52)), (1, C(z=1.26, cx=0.50, cy=0.54, dolly=0.16))],
  [], pre=[SCREEN_GLOW], name='s23_bus_phone_ping')

S(T('s24'), 'city_brokers_tower', [(0, C(z=1.14, cx=0.44, cy=0.46)), (1, C(z=1.32, cx=0.54, cy=0.48, tx=40, dolly=0.16))],
  [], pre=[FX.flicker((480, 640), 140, (1.0, 0.8, 0.3), 0.20, 1.5)], post=[RAIN_NIGHT], tin='flash', name='s24_data_brokers')

S(T('s25'), 'transit_concourse', [(0, C(z=1.08, cx=0.50, cy=0.54)), (1, C(z=1.22, cx=0.54, cy=0.56, dolly=0.14))],
  [Fig(*path(620, 940, 875, 875, T('s25'), T('s26')), 0.30, lambda t, u: PO.walk(t, 0.9), face=1, rim=RIM_CYAN)],
  name='s25_city_around_you')

S_IL(T('s26'), 'ble_mesh', tin='cut', name='s26_illus_ble_1')
S_IL(T('s27'), 'ble_mesh', tin='cut', name='s27_illus_ble_2')

S(T('s28'), 'night_crosswalk', [(0, C(z=1.20, cx=0.65, cy=0.50)), (1, C(z=1.38, cx=0.72, cy=0.46, dolly=0.16))],
  [Fig(680, 920, 0.31, lambda t, u: PO.walk(t, 0.8), face=1, rim=RIM_MOON)],
  pre=[FX.ir_led_blink((1476, 383), r=18, period=0.9)], post=[RAIN_NIGHT], name='s28_ordinary_corner')

# ======================= SECTION 4: FACE & GAIT BIOMETRICS (s29 .. s37) =======================
S(T('s29'), 'bathroom_mirror', [(0, C(z=1.06, cx=0.50, cy=0.50)), (1, C(z=1.20, cx=0.50, cy=0.48, dolly=0.14))],
  [Fig(960, 990, 0.56, lambda t, u: PO.hands_look(t), face=1, rim=RIM_WARM)],
  tin='black', name='s29_day6_beanie')

S(T('s29', 'sunglasses'), 'night_crosswalk', [(0, C(z=1.08, cx=0.44, cy=0.58)), (1, C(z=1.22, cx=0.54, cy=0.58, tx=45, dolly=0.12))],
  [Fig(*path(420, 740, 910, 910, T('s29', 'sunglasses'), T('s30')), 0.33, lambda t, u: PO.coat_collar(t, 0.88), face=1, rim=RIM_MOON)],
  post=[RAIN_NIGHT], name='s29b_sunglasses_city')

S(T('s30'), 'corner_bodega', [(0, C(z=1.10, cx=0.48, cy=0.54)), (1, C(z=1.24, cx=0.52, cy=0.54, dolly=0.12))],
  [Fig(880, 945, 0.42, lambda t, u: PO.stand(t), face=1, rim=RIM_WARM)],
  name='s30_movie_disguise')

S(T('s31'), 'self_checkout_aisle', [(0, C(z=1.08, cx=0.56, cy=0.55)), (1, C(z=1.28, cx=0.66, cy=0.52, tx=40, dolly=0.16))],
  [Fig(*path(680, 960, 925, 925, T('s31'), TE('s31')), 0.40, lambda t, u: PO.walk(t, 0.78), face=1, rim=RIM_CYAN)],
  pre=[FX.ir_led_blink((1209, 352), r=20, pulses=(T('s31', 'camera'),))], tin='whip', name='s31_self_checkout_lens')
IMPULSES.append((T('s31', 'camera'), 0.18))

S_IL(T('s32'), 'biometrics_scan', tin='cut', name='s32_illus_face_1')
S_IL(T('s33'), 'biometrics_scan', tin='cut', name='s33_illus_gait_2')

S(T('s34'), 'night_crosswalk', [(0, C(z=1.14, cx=0.60, cy=0.52)), (1, C(z=1.32, cx=0.68, cy=0.50, dolly=0.16))],
  [Fig(*path(620, 940, 925, 925, T('s34'), T('s35')), 0.32, lambda t, u: PO.walk(t, 0.92), face=1, rim=RIM_CYAN)],
  pre=[FX.ir_led_blink((1476, 383), r=20, period=0.8)], post=[RAIN_NIGHT], name='s34_gait_50m')

S(T('s35'), 'transit_concourse', [(0, C(z=1.12, cx=0.46, cy=0.56)), (1, C(z=1.26, cx=0.54, cy=0.56, tx=35))],
  [Fig(*path(520, 860, 880, 880, T('s35'), T('s36')), 0.31, lambda t, u: PO.walk(t, 0.88), face=1, rim=RIM_CYAN)],
  name='s35_cadence')

S(T('s36'), 'alley_stoop', [(0, C(z=1.08, cx=0.52, cy=0.58)), (1, C(z=1.32, cx=0.56, cy=0.64, dolly=0.20))],
  [Fig(860, 905, 0.42, lambda t, u: PO.crouch(t, 0.82), face=-1, rim=RIM_WARM)],
  tin='whip', name='s36_pebble_shoe')

S(T('s37'), 'alley_stoop', [(0, C(z=1.18, cx=0.52, cy=0.58)), (1, C(z=1.32, cx=0.64, cy=0.56, tx=40, dolly=0.14))],
  [Fig(*path(760, 1080, 905, 905, T('s37'), T('s37', 'chain')), 0.40, lambda t, u: PO.walk_limp(t, 0.82), face=1, rim=RIM_WARM)],
  name='s37_walk_limp')

S(T('s37', 'chain'), 'corner_bodega', [(0, C(z=1.12, cx=0.54, cy=0.54)), (1, C(z=1.26, cx=0.62, cy=0.54, tx=35, dolly=0.12))],
  [Fig(1040, 950, 0.42, lambda t, u: PO.count_cash(t), face=1, rim=RIM_WARM)],
  tin='whip', name='s37b_corner_bodega')

# ======================= SECTION 5: THE CASH WALL (s38 .. s46) =======================
S(T('s38'), 'diner_booths_day', [(0, C(z=1.12, cx=0.48, cy=0.55)), (1, C(z=1.26, cx=0.54, cy=0.55, dolly=0.14))],
  [Fig(940, 955, 0.44, lambda t, u: PO.count_cash(t), face=-1, rim=RIM_WARM)],
  tin='black', name='s38_day11_cash_2800')

S(T('s39'), 'leasing_glass_desk', [(0, C(z=1.08, cx=0.46, cy=0.55)), (1, C(z=1.24, cx=0.56, cy=0.55, tx=35, dolly=0.14))],
  [Fig(860, 940, 0.42, lambda t, u: PO.count_cash(t), face=1, rim=RIM_CYAN)],
  name='s39_leasing_desk')

S(T('s40'), 'leasing_glass_desk', [(0, C(z=1.26, cx=0.64, cy=0.54)), (1, C(z=1.38, cx=0.70, cy=0.52, dolly=0.12))],
  [Fig(890, 940, 0.42, lambda t, u: PO.stand(t), face=1, rim=RIM_CYAN)],
  pre=[FX.glow_pulse((1230, 500, 1420, 635), 0.22, 2.2, 0.4)], tin='cut', name='s40_clerk_refuses')

S(T('s41'), 'motel_neon_night', [(0, C(z=1.08, cx=0.44, cy=0.56)), (1, C(z=1.24, cx=0.52, cy=0.56, tx=-30, dolly=0.14))],
  [Fig(*path(720, 540, 910, 910, T('s41'), T('s41', 'prepaid')), 0.34, lambda t, u: PO.walk_limp(t, 0.78), face=-1, rim=RIM_NEON)],
  pre=[NEON_FLICK], post=[RAIN_NIGHT], tin='whip', name='s41_motel_scanner')

S(T('s41', 'prepaid'), 'self_checkout_aisle', [(0, C(z=1.22, cx=0.58, cy=0.52)), (1, C(z=1.36, cx=0.66, cy=0.50, dolly=0.14))],
  [Fig(920, 925, 0.40, lambda t, u: PO.stand(t), face=1, rim=RIM_CYAN)],
  pre=[FX.ir_led_blink((1209, 352), r=20, pulses=(T('s41', 'IMEI') if 'imei' in ' '.join(w['w'].lower() for w in E.LINE['s41']['words']) else TE('s41') - 1.5,))],
  name='s41b_burner_timestamp')

S(T('s42'), 'city_brokers_tower', [(0, C(z=1.10, cx=0.50, cy=0.56)), (1, C(z=1.22, cx=0.56, cy=0.56, dolly=0.12))],
  [Fig(840, 925, 0.32, lambda t, u: PO.walk_limp(t, 0.8), face=1, rim=RIM_CYAN)],
  post=[RAIN_NIGHT], name='s42_cash_no_roof')

S(T('s43'), 'boatyard_drydock', [(0, C(z=1.06, cx=0.48, cy=0.54)), (1, C(z=1.22, cx=0.54, cy=0.54, tx=40, dolly=0.14))],
  [Fig(*path(360, 720, 865, 865, T('s43'), TE('s43')), 0.33, lambda t, u: PO.walk_limp(t, 0.78), face=1, rim=RIM_MOON)],
  tin='black', name='s43_coastal_harbor')

S(T('s44'), 'boatyard_drydock', [(0, C(z=1.24, cx=0.58, cy=0.56)), (1, C(z=1.38, cx=0.66, cy=0.56, dolly=0.14))],
  [Fig(820, 860, 0.34, lambda t, u: PO.reach(t, 0.9), face=1, rim=RIM_DAWN)],
  name='s44_scrape_hulls')

S(T('s45'), 'attic_room_night', [(0, C(z=1.08, cx=0.46, cy=0.56)), (1, C(z=1.22, cx=0.52, cy=0.56, dolly=0.12))],
  [Fig(640, 945, 0.44, lambda t, u: PO.count_cash(t), face=1, rim=RIM_WARM)],
  pre=[ATTIC_RAIN], name='s45_attic_room_cash')

S(T('s46'), 'attic_room_night', [(0, C(z=1.18, cx=0.58, cy=0.50)), (1, C(z=1.30, cx=0.62, cy=0.48, dolly=0.12))],
  [Fig(760, 940, 0.43, lambda t, u: PO.look(t, up=0.12), face=1, rim=RIM_WARM)],
  pre=[ATTIC_RAIN], name='s46_three_quiet_days')

# ======================= SECTION 6: PEAK — DAY 14 & THE MAILBOX (s47 .. s61) =======================
S(T('s47'), 'harbor_street_rain', [(0, C(z=1.18, cx=0.38, cy=0.60)), (1, C(z=1.28, cx=0.54, cy=0.58, tx=45, dolly=0.10))],
  [Fig(*path(520, 880, 742, 742, T('s47'), TE('s47')), 0.29, lambda t, u: PO.coat_collar(t, 0.8), face=1, rim=RIM_WARM)],
  pre=[DINER_GLOW], post=[RAIN_HEAVY], tin='black', name='s47_day14_callback')

S(T('s48'), 'harbor_headlights', [(0, C(z=1.18, cx=0.52, cy=0.58)), (1, C(z=1.38, cx=0.56, cy=0.58, dolly=0.18))],
  [Fig(1340, 915, 0.36, lambda t, u: PO.coat_collar(t, 0.72), face=-1, rim=RIM_CYAN)],
  pre=[FX.headlight_sweep((880, 698), (1030, 698), T('s48'), TE('s48'), 230)], post=[RAIN_HEAVY], name='s48_stomach_drops')

S(T('s49'), 'harbor_headlights', [(0, C(z=1.28, cx=0.50, cy=0.58)), (1, C(z=1.10, cx=0.46, cy=0.54, tx=-45, dolly=-0.14))],
  [Fig(1360, 915, 0.36, lambda t, u: PO.look(t, up=0.05), face=-1, rim=RIM_WARM)],
  post=[RAIN_NIGHT], tin='flash', name='s49_sedan_turns')

S(T('s50'), 'harbor_alley_pole', [(0, C(z=1.22, cx=0.42, cy=0.52)), (1, C(z=1.10, cx=0.50, cy=0.54, dolly=-0.10))],
  [Fig(1120, 745, 0.29, lambda t, u: PO.stand(t), face=-1, rim=RIM_MOON)],
  post=[RAIN_NIGHT], name='s50_traffic_counter')

S(T('s51'), 'harbor_street_rain', [(0, C(z=1.12, cx=0.52, cy=0.56)), (1, C(z=1.26, cx=0.60, cy=0.54, dolly=0.14))],
  [Fig(1020, 742, 0.29, lambda t, u: PO.hands_look(t), face=1, rim=RIM_CYAN)],
  pre=[DINER_GLOW], post=[RAIN_NIGHT], name='s51_beat_machines')

S(T('s52'), 'attic_room_night', [(0, C(z=1.08, cx=0.56, cy=0.50)), (1, C(z=1.24, cx=0.66, cy=0.46, dolly=0.14))],
  [Fig(760, 945, 0.44, lambda t, u: PO.walk(t, 0.65), face=1, rim=RIM_WARM)],
  pre=[ATTIC_RAIN], tin='whip', name='s52_attic_calendar')

S(T('s53'), 'attic_room_night', [(0, C(z=1.38, cx=0.78, cy=0.40)), (1, C(z=1.56, cx=0.82, cy=0.38, dolly=0.18))],
  [], pre=[ATTIC_RAIN], name='s53_oct14_birthday')

S(T('s54'), 'attic_room_night', [(0, C(z=1.18, cx=0.52, cy=0.54)), (1, C(z=1.30, cx=0.48, cy=0.54, dolly=0.10))],
  [Fig(740, 945, 0.44, lambda t, u: PO.shiver(t, 0.25), face=1, rim=RIM_WARM)],
  pre=[ATTIC_RAIN], name='s54_only_want_know')

S(T('s55'), 'pharmacy_aisle', [(0, C(z=1.08, cx=0.56, cy=0.55)), (1, C(z=1.24, cx=0.68, cy=0.52, tx=40, dolly=0.14))],
  [Fig(980, 935, 0.40, lambda t, u: PO.reach(t, 0.85), face=1, rim=RIM_WARM)],
  tin='whip', name='s55_pharmacy_card')

S(T('s56'), 'mailbox_curb_rain', [(0, C(z=1.10, cx=0.54, cy=0.56)), (1, C(z=1.32, cx=0.60, cy=0.56, dolly=0.18))],
  [Fig(890, 745, 0.34, lambda t, u: PO.drop_item(u, t), face=1, rim=RIM_MOON)],
  post=[RAIN_HEAVY], tin='cut', name='s56_blue_mailbox_drop')
IMPULSES.append((T('s56', 'drop'), 0.20))

S(T('s57'), 'mailbox_curb_rain', [(0, C(z=1.32, cx=0.60, cy=0.56)), (1, C(z=1.48, cx=0.60, cy=0.54, dolly=0.14))],
  [Fig(*path(890, 620, 745, 745, T('s57'), TE('s57')), 0.34, lambda t, u: PO.coat_collar(t, 0.82), face=-1, rim=RIM_MOON)],
  post=[RAIN_HEAVY], tin='black', name='s57_defeated_yourself')

S_IL(T('s58'), 'mail_scan', tin='cut', name='s58_illus_mail_1')
S_IL(T('s59'), 'mail_scan', tin='cut', name='s59_illus_mail_2')
S_IL(T('s60'), 'mail_scan', tin='flash', name='s60_illus_mail_3')

S(T('s61'), 'harbor_street_rain', [(0, C(z=1.14, cx=0.46, cy=0.58)), (1, C(z=1.28, cx=0.58, cy=0.56, tx=35, dolly=0.14))],
  [Fig(840, 742, 0.29, lambda t, u: PO.stand(t), face=1, rim=RIM_CYAN)],
  pre=[DINER_GLOW], post=[RAIN_NIGHT], name='s61_skip_tracers_rule')

# ======================= SECTION 7: THE HONEST PART (s62 .. s65) =======================
S(T('s62'), 'attic_room_night', [(0, C(z=1.06, cx=0.48, cy=0.54)), (1, C(z=1.18, cx=0.52, cy=0.52, dolly=0.10))],
  [Fig(740, 945, 0.44, lambda t, u: PO.sit_hug(t, 0.2), face=1, rim=RIM_WARM)],
  pre=[ATTIC_RAIN], tin='black', name='s62_honest_truth')

S(T('s63'), 'leasing_glass_desk', [(0, C(z=1.10, cx=0.48, cy=0.55)), (1, C(z=1.22, cx=0.54, cy=0.54, dolly=0.12))],
  [Fig(780, 940, 0.42, lambda t, u: PO.stand(t), face=1, rim=RIM_CYAN)],
  name='s63_legal_leaving')

S(T('s64'), 'diner_counter', [(0, C(z=1.10, cx=0.46, cy=0.56)), (1, C(z=1.22, cx=0.52, cy=0.56, dolly=0.12))],
  [Fig(680, 940, 0.44, lambda t, u: PO.count_cash(t), face=1, rim=RIM_WARM)],
  pre=[FX.window_rain((80, 140, 920, 610))], name='s64_14_days_cash')

S(T('s65'), 'boatyard_drydock', [(0, C(z=1.10, cx=0.45, cy=0.56)), (1, C(z=1.26, cx=0.55, cy=0.54, dolly=0.14))],
  [Fig(640, 865, 0.34, lambda t, u: PO.shiver(t, 0.45), face=1, rim=RIM_MOON)],
  name='s65_year_two_gatekeeper')

# ======================= SECTION 8: ENDING & QUESTION (s66 .. s69) =======================
S(T('s66'), 'bus_seat_phone', [(0, C(z=1.08, cx=0.50, cy=0.52)), (1, C(z=1.32, cx=0.52, cy=0.54, dolly=0.20))],
  [], pre=[SCREEN_GLOW], tin='black', name='s66_bus_phone_dies')

S(T('s67'), 'attic_room_night', [(0, C(z=1.12, cx=0.60, cy=0.48)), (1, C(z=1.22, cx=0.58, cy=0.46, dolly=0.10))],
  [Fig(720, 945, 0.44, lambda t, u: PO.look(t, up=0.15), face=1, rim=RIM_WARM)],
  pre=[ATTIC_RAIN], name='s67_rain_attic_glass')

S(T('s68'), 'harbor_street_rain', [(0, C(z=1.06, cx=0.52, cy=0.56)), (1, C(z=1.18, cx=0.48, cy=0.54, dolly=0.12))],
  [Fig(940, 742, 0.28, lambda t, u: PO.stand(t), face=1, rim=RIM_CYAN)],
  pre=[DINER_GLOW], post=[RAIN_NIGHT], name='s68_1975_world')

s_last = S(T('s69'), 'attic_room_night', [(0, C(z=1.12, cx=0.54, cy=0.52)), (1, C(z=1.02, cx=0.50, cy=0.50, dolly=-0.08))],
           [Fig(740, 945, 0.43, lambda t, u: PO.stand(t), face=1, rim=RIM_WARM)],
           pre=[ATTIC_RAIN], name='s69_question_outro')
s_last.tout = 'fadeout'

for a, b in zip(SH, SH[1:]):
    a.t1 = b.t0
SH[-1].t1 = TOTAL

if __name__ == '__main__':
    durs = [s.t1 - s.t0 for s in SH]
    print(f'Shots: {len(SH)} | Total: {TOTAL:.2f}s | Avg shot: {sum(durs)/len(SH):.2f}s | Max shot: {max(durs):.2f}s')
    for s in SH:
        if s.t1 - s.t0 > 12.0:
            print('  LONG SHOT:', s.name, round(s.t1 - s.t0, 2))
