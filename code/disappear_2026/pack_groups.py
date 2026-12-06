"""Pack script_lines.txt into vo_long/groups.json cleanly by story section (400-850 chars each)."""
import json, os

EP = os.environ.get('EP_DIR', r'C:\Users\VankuScarce\unlikely-you-pipeline\episodes\disappear_2026')
lines = [l.strip().split('|', 1) for l in open(os.path.join(EP, 'script_lines.txt'), encoding='utf-8') if '|' in l]
D = dict(lines)

GROUPS = [
    ('g00', ['o01', 'o02', 'o03', 'o04', 'o05', 'o06', 'o07', 'o08']),
    ('g01', ['s01', 's02', 's03', 's04', 's05']),
    ('g02', ['s06', 's07', 's08', 's09', 's10']),
    ('g03', ['s11', 's12', 's13', 's14']),
    ('g04', ['s15', 's16', 's17', 's18', 's19']),
    ('g05', ['s20', 's21', 's22', 's23']),
    ('g06', ['s24', 's25', 's26', 's27', 's28']),
    ('g07', ['s29', 's30', 's31', 's32']),
    ('g08', ['s33', 's34', 's35', 's36', 's37']),
    ('g09', ['s38', 's39', 's40', 's41', 's42']),
    ('g10', ['s43', 's44', 's45', 's46']),
    ('g11', ['s47', 's48', 's49', 's50', 's51']),
    ('g12', ['s52', 's53', 's54', 's55', 's56']),
    ('g13', ['s57', 's58', 's59', 's60', 's61']),
    ('g14', ['s62', 's63', 's64', 's65']),
    ('g15', ['s66', 's67', 's68', 's69']),
]

covered = [lid for _, ls in GROUPS for lid in ls]
assert covered == [lid for lid, _ in lines], f"Mismatch: {len(covered)} vs {len(lines)}"

out = []
for gid, ls in GROUPS:
    plain = ' '.join(D[l] for l in ls)
    out.append({'id': gid, 'lines': ls, 'plain': plain})
    print(f'{gid}: {len(ls)} lines, {len(plain)} chars')

os.makedirs(os.path.join(EP, 'vo_long'), exist_ok=True)
with open(os.path.join(EP, 'vo_long', 'groups.json'), 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print('Total groups:', len(out), 'Total chars:', sum(len(g['plain']) for g in out))
