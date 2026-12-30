# va_thanh_ghi_sh2.py <src> : nhu sh4/va_thanh_ghi.py (dung lai ma cua no) + ee.c: ham viet tay sub_X -> may_sub_X, goi ban goc qua nx_vao. Chay SAU va_do_sh2.py
import re, sys
t = open('/mnt/c/port/tools/lsfg/ports/sh4/va_thanh_ghi.py', encoding='utf-8').read()
a = t.index("f = 'src/win32/dinput.c'; s = mo(f)"); b = t.index('# ---- CMake\n')
moi = r'''
f = 'src/game/ee.c'; s = mo(f)
gen = sorted(set(re.findall(r'\bsub_[0-9A-F]{8}_gen\b', s)))
s = re.sub(r'(?<!void )\b(sub_[0-9A-F]{8}_gen)\(\);', r'nx_vao(\1);', s)
k = len(re.findall(r'\brt_resolve\((0x[0-9A-Fa-f]+u?)\)\(\);', s)); s = re.sub(r'\brt_resolve\((0x[0-9A-Fa-f]+u?)\)\(\);', r'nx_vao(rt_resolve(\1));', s); print('rt_resolve goi thang', k)
ten = sorted(set(re.findall(r'(?m)^void (sub_[0-9A-F]{8})\(void\)', s)))
s = re.sub(r'\b(sub_[0-9A-F]{8})\b(?!_gen)', r'may_\1', s)
ghi(f, s)
open(H + 'src/recomp/nx_cau.c', 'w').write('#define NX_DO_CAU\n#include "%snx_thanh_ghi.c"\n' % M + ''.join('void may_%s(void);\nvoid %s(void) { nx_cau_ra(may_%s); }\n' % (x, x, x) for x in ten))
print('ham viet tay', len(ten), 'goi ban goc', len(gen), s.count('nx_vao('))

'''
t = t[:a] + moi + t[b:].replace('add_executable(sh4 ', 'add_executable(sh2 ')
exec(compile(t, 'va_thanh_ghi_sh2', 'exec'))
