# va_do_sh2.py <src> : do CPU/GPU moi khung (sh2-lsfg.log) + lay mau CPU (nx_lay_mau). Khong doi hinh. Bak .bak-20261225d
#   GPU chi do khi co sdmc:/config/lay_mau/do_gpu.txt luc mo game
import sys, os, shutil
H = sys.argv[1].rstrip('/') + '/'; T = '/mnt/c/port/tools/'; B = '.bak-20261225d'
def mo(f):
    if not os.path.exists(H + f + B): shutil.copy(H + f, H + f + B)
    return open(H + f + B, encoding='utf-8').read()
def ghi(f, s):
    if open(H + f, encoding='utf-8').read() != s: open(H + f, 'w', encoding='utf-8').write(s)
def thay(s, a, b, n=1): assert s.count(a) == n, (s.count(a), a[:90]); return s.replace(a, b)
f = 'src/lsfg/lsfg_sh12.c'; s = mo(f)
s = thay(s, 'static void swap(SDL_Window* win) {', 'static double cpu_ms, cpu_max, fin_ms, fin_max, khung0;\nextern unsigned me_canh(void);\nextern __thread double me_ngu;\nstatic double ngu_ms;\nextern void nx_lay_mau_toi(void);\nextern void nx_do_khung(double), nx_do_in(void (*)(const char*, ...));\nstatic void swap(SDL_Window* win) {')
s = thay(s, 'static void report(void)\n{', 'static void do_in(void);\nstatic void report(void)\n{')
s = thay(s, '    n_real = n_gen = n_skip = n_low = 0; wait_s = 0; t0 = t;\n}\n', '    do_in();\n    n_real = n_gen = n_skip = n_low = 0; wait_s = 0; t0 = t;\n}\n')
s = thay(s, 'void sh12_swap(SDL_Window* win, int w, int h, int want)\n{\n    int gen = 0;\n    double t;\n', '''static void do_in(void)
{
    double n = n_real ? n_real : 1;
    say("   phong %u: CPU %.2f ms/khung (max %.1f) | GPU con lai %.2f (max %.1f)", me_canh(), cpu_ms / n, cpu_max, fin_ms / n, fin_max);
    say("   ban that %.2f ms/khung (tru cho nhip %.2f)", (cpu_ms - ngu_ms) / n, ngu_ms / n);
    nx_do_in(say);
    cpu_ms = cpu_max = fin_ms = fin_max = ngu_ms = 0;
}
static void do_khung(void)
{
    static int gpu = -1; static void (*rd)(I, I, I, I, U, U, void*);
    double a = now_s(), c;
    if (gpu < 0) { FILE* q = fopen("sdmc:/config/lay_mau/do_gpu.txt", "r"); gpu = q != NULL; if (q) fclose(q); rd = eglGetProcAddress("glReadPixels"); }
    nx_lay_mau_toi();
    if (khung0 > 0) { c = (a - khung0) * 1000; if (c < 250) { cpu_ms += c; ngu_ms += me_ngu * 1000; nx_do_khung(c - me_ngu * 1000); if (c > cpu_max) cpu_max = c; } }
    me_ngu = 0;
    if (gpu && rd) { I px[1]; rd(0, 0, 1, 1, 0x1908, 0x1401, px); c = (now_s() - a) * 1000; fin_ms += c; if (c > fin_max) fin_max = c; }
}
void sh12_swap(SDL_Window* win, int w, int h, int want)
{
    int gen = 0;
    double t;
    do_khung();
''')
s = thay(s, '    cf_overlay_beat(w, h);\n    report();\n}', '    cf_overlay_beat(w, h);\n    report();\n    khung0 = now_s();\n}')
ghi(f, s)
f = 'src/game/ee.c'; s = mo(f); s = thay(s, 'enum { EVENT_IN_GAME = 4,', 'unsigned me_canh(void) { return MEM32(EE_ROOM_ID) & 0xFFFF; }\nenum { EVENT_IN_GAME = 4,'); ghi(f, s)
f = 'src/win32/kernel32.c'; s = mo(f); s = thay(s, '    usleep(ARG(0) ? ARG(0) * 1000u : 100);\n', '    { uint64_t a = now_ns(); usleep(ARG(0) ? ARG(0) * 1000u : 100); me_ngu += (now_ns() - a) * 1e-9; }\n'); s = thay(s, 'WINAPI(Sleep, "Sleep", 1) {', 'static uint64_t now_ns(void);\n__thread double me_ngu;  /* giay da ngu trong Sleep, theo luong */\nWINAPI(Sleep, "Sleep", 1) {'); ghi(f, s)
f = 'CMakeLists.txt'; s = mo(f); k = 'COMPILE_DEFINITIONS "RUNG_TEN=\\"sh2-nx\\"")\n'; q = T + 'mau_ma_switch/nx_lay_mau.c'
s = thay(s, k, k + '  target_sources(sh2 PRIVATE "%s" "/mnt/c/port/tools/mau_ma_switch/nx_do_cau.c")\n  set_source_files_properties("/mnt/c/port/tools/mau_ma_switch/nx_do_cau.c" PROPERTIES COMPILE_FLAGS "-O2 -isystem /opt/devkitpro/libnx/include")\n  set_source_files_properties("%s" PROPERTIES COMPILE_FLAGS "-O2 -isystem /opt/devkitpro/libnx/include")\n' % (q, q))
ghi(f, s); print('va do sh2 xong')
