"""va_nhip_sh12.py: them bo tinh nhip vao lsfg_sh12.c (SH1, SH2) + CMake. Chay trong WSL: python3 va_nhip_sh12.py ~/sh1_vi/pc_port/CMakeLists.txt"""
import os, shutil, sys
H = os.path.dirname(os.path.abspath(__file__))
def va(p, cap, dau):
    s = open(p, encoding='utf-8', newline='').read().replace('\r\n', '\n')
    if dau in s: print('da va', p); return
    for a, b in cap:
        assert s.count(a) == 1, (p, s.count(a), a[:70]); s = s.replace(a, b)
    shutil.copy(p, p + '.bak-20261224a'); open(p, 'w', encoding='utf-8', newline='').write(s); print('OK', p)
va(os.path.join(H, 'lsfg_sh12.c'), [
 ('static FILE* lg;\n', '''#include <switch.h>
/* moc nop anh cho bo tinh nhip (lsfg_switch/src/nhip.cpp) */
Result __real_nwindowQueueBuffer(NWindow* a, s32 b, const NvMultiFence* c);
Result __wrap_nwindowQueueBuffer(NWindow* a, s32 b, const NvMultiFence* c)
{
    Result r = __real_nwindowQueueBuffer(a, b, c);
    if (R_SUCCEEDED(r)) lsw_nhip_nop(c);
    return r;
}
static FILE* lg;
'''),
 ('    if (g) say("LSFG BAT', '    if (g) say("bo tinh nhip: %d", lsw_nhip_bat());\n    if (g) say("LSFG BAT'),
 ('            lsw_gl_run(g);\n', '            if (want == 1) lsw_nhip_tinh(&p);   /* phim 15 fps (want 2) da co gian cach rieng */\n            lsw_gl_timestamps(g, p.timestamps, p.count);\n            lsw_gl_run(g);\n'),
 ('                swap(win);                                                                     /* khung sinh */\n', '                lsw_nhip_nhan(1, 0);\n                swap(win);                                                                     /* khung sinh */\n'),
 ('    swap(win);                                                                                 /* khung that */\n', '    lsw_nhip_nhan(0, 0);\n    swap(win);                                                                                 /* khung that */\n'),
 ('    n_real = n_gen = n_skip = n_low = 0; wait_s = 0; t0 = t;\n', '    { char b[400] = ""; lsw_nhip_bao(b, sizeof b); say("   %s", b); }\n    n_real = n_gen = n_skip = n_low = 0; wait_s = 0; t0 = t;\n'),
], 'lsw_nhip')
for c in sys.argv[1:]:
    va(c, [('PRIVATE sh12lsfg)\n', 'PRIVATE sh12lsfg)\n  target_link_options(${EXECUTABLE_NAME} PRIVATE -Wl,--wrap=nwindowQueueBuffer)\n')], '--wrap=nwindowQueueBuffer')
    shutil.copy(os.path.join(H, 'lsfg_sh12.c'), os.path.join(os.path.dirname(c), 'lsfg_nx', 'lsfg_sh12.c'))
