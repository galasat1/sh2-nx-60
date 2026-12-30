/* LSFG cho SH1 (SilentHillPC) va SH2 (sh2-nx) - Me 22/12/2026. Thay cho SDL_GL_SwapWindow: anh that da ve xong tren FB 0.
 *   sh12_swap(win, w, h, want): want 0 = hien nhu cu (game dang chay nhip 60), 1 = x2, 2 = x2 cho phim 15 fps (gian deu khung).
 * Tu luu/tra moi trang thai GL dung toi, nen renderer cua port khong can biet.
 * LSFG_INI1/LSFG_LOG/LSFG_PORT dat trong CMake. Thieu ini rieng -> sdmc:/config/lsfg/lsfg.ini */
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <time.h>
#include <SDL2/SDL.h>
#include "lsfg_switch.h"

extern void* eglGetProcAddress(const char*);
extern void cf_overlay_beat(uint32_t w, uint32_t h);
static uint64_t extra;
unsigned long long lsw_extra_presented(void) { return __atomic_load_n(&extra, __ATOMIC_RELAXED); }

typedef unsigned int U; typedef int I;
static void (*p_get)(U, I*); static void (*p_geti)(U, U, I*); static void (*p_get64i)(U, U, int64_t*);
static void (*p_sampler)(U, U); static void (*p_storage)(U, I, U, I, I);
static void (*p_blit)(I, I, I, I, I, I, I, I, U, U);
static void (*p_ubase)(U, U, U); static void (*p_urange)(U, U, U, intptr_t, intptr_t); static void (*p_usebuf)(U, U);
static U (*p_err)(void); static const unsigned char* (*p_str)(U);
static void (*p_bindfb)(U, U); static void (*p_fbtex)(U, U, U, U, I); static void (*p_genfb)(I, U*);
static void (*p_gentex)(I, U*); static void (*p_deltex)(I, const U*); static void (*p_bindtex)(U, U);
static void (*p_active)(U); static void (*p_prog)(U); static void (*p_en)(U); static void (*p_dis)(U);
static unsigned char (*p_isen)(U);
enum { TEX2D = 0x0DE1, TEX0 = 0x84C0, UBO = 0x8A11, RFB = 0x8CA8, DFB = 0x8CA9, COL0 = 0x8CE0, CBIT = 0x4000, NEAR_ = 0x2600, LIN = 0x2601, SCIS = 0x0C11 };

#include <switch.h>
/* moc nop anh cho bo tinh nhip (lsfg_switch/src/nhip.cpp) */
Result __real_nwindowQueueBuffer(NWindow* a, s32 b, const NvMultiFence* c);
Result __wrap_nwindowQueueBuffer(NWindow* a, s32 b, const NvMultiFence* c)
{
    Result r = __real_nwindowQueueBuffer(a, b, c);
    if (R_SUCCEEDED(r)) lsw_nhip_nop(c);
    return r;
}
static FILE* lg;
static void say(const char* fmt, ...)
{
    va_list ap;
    if (!lg) lg = fopen(LSFG_LOG, "w");
    if (!lg) return;
    va_start(ap, fmt); vfprintf(lg, fmt, ap); va_end(ap);
    fputc('\n', lg); fflush(lg);
}
static void lsw_say(int level, const char* msg) { say("[lsfg %d] %s", level, msg); }
static double now_s(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec * 1e-9; }

static LswGl* g;
static int state;   /* 0 chua thu, 1 chay, -1 tat */
static U fb_a, fb_b, real_tex;
static int rw, rh, was_on;
static uint64_t n_real, n_gen, n_skip, n_low;
static double t0, wait_s, last_real, ema;

static int load(void)
{
#define L(v, n) if (!(*(void**)&v = eglGetProcAddress(n))) { say("thieu %s", n); return 0; }
    L(p_get, "glGetIntegerv") L(p_geti, "glGetIntegeri_v") L(p_get64i, "glGetInteger64i_v") L(p_sampler, "glBindSampler")
    L(p_storage, "glTexStorage2D") L(p_blit, "glBlitFramebuffer") L(p_ubase, "glBindBufferBase") L(p_urange, "glBindBufferRange")
    L(p_usebuf, "glBindBuffer") L(p_err, "glGetError") L(p_str, "glGetString") L(p_bindfb, "glBindFramebuffer")
    L(p_fbtex, "glFramebufferTexture2D") L(p_genfb, "glGenFramebuffers") L(p_gentex, "glGenTextures") L(p_deltex, "glDeleteTextures")
    L(p_bindtex, "glBindTexture") L(p_active, "glActiveTexture") L(p_prog, "glUseProgram") L(p_en, "glEnable") L(p_dis, "glDisable")
    L(p_isen, "glIsEnabled")
    return 1;
}

#define NU 16
#define NB 8
static struct { I tex[NU], smp[NU], unit, prog, ubo[NB], ub, rfb, dfb, scis; int64_t off[NB], size[NB]; } sv;
static void save(void)
{
    p_get(0x84E0, &sv.unit); p_get(0x8B8D, &sv.prog); p_get(0x8A28, &sv.ub); p_get(0x8CAA, &sv.rfb); p_get(0x8CA6, &sv.dfb);
    sv.scis = p_isen(SCIS);
    for (int i = 0; i < NU; i++) { p_active(TEX0 + i); p_get(0x8069, &sv.tex[i]); p_get(0x8919, &sv.smp[i]); }
    for (int i = 0; i < NB; i++) { p_geti(0x8A28, i, &sv.ubo[i]); p_get64i(0x8A29, i, &sv.off[i]); p_get64i(0x8A2A, i, &sv.size[i]); }
}
static void restore(void)
{
    for (int i = 0; i < NU; i++) { p_active(TEX0 + i); p_bindtex(TEX2D, sv.tex[i]); p_sampler(i, sv.smp[i]); }
    for (int i = 0; i < NB; i++) {
        if (sv.ubo[i] && sv.size[i] > 0) p_urange(UBO, i, sv.ubo[i], sv.off[i], sv.size[i]);
        else p_ubase(UBO, i, sv.ubo[i]);
    }
    p_usebuf(UBO, sv.ub); p_prog(sv.prog); p_active(sv.unit);
    p_bindfb(RFB, sv.rfb); p_bindfb(DFB, sv.dfb);
    if (sv.scis) p_en(SCIS); else p_dis(SCIS);
}

#ifdef LSFG_GLDBG   /* do loi GL cua port: in ten ham gay loi (toi da 12 dong) */
static void dbg_cb(U s, U ty, U id, U sev, I len, const char* m, const void* u) { static int n; (void)s; (void)id; (void)sev; (void)len; (void)u; if (ty == 0x824C && n++ < 12) say("[gl] %s", m); }
static void dbg_on(void)
{
    void (*cb)(void*, const void*) = (void (*)(void*, const void*))eglGetProcAddress("glDebugMessageCallback");
    if (cb) { p_en(0x92E0); p_en(0x8242); cb((void*)dbg_cb, 0); }
}
#endif
static void start(int w, int h)
{
    char err[256] = "";
    double a = now_s();
    t0 = a;
    if (!load()) { state = -1; say("LSFG TAT: thieu ham GL"); return; }
#ifdef LSFG_GLDBG
    dbg_on();
#endif
    lsw_set_log(lsw_say);
    lsw_set_port_folder(LSFG_PORT);
    if (lsw_load_config(LSFG_INI1) != 0) lsw_load_config(NULL);
    say("GL %s / GLSL %s, cua so %dx%d", p_str(0x1F02), p_str(0x8B8C), w, h);
    lsw_set_docked(h > 720);
    save();
    g = lsw_gl_create(w, h, err, sizeof err);
    restore();
    while (p_err()) {}
    state = g ? 1 : -1;
    if (g) say("bo tinh nhip: %d", lsw_nhip_bat());
    if (g) say("LSFG BAT %ux%u (%.1f s)", lsw_gl_width(g), lsw_gl_height(g), now_s() - a);
    else say("LSFG TAT (%.1f s) %s", now_s() - a, err);
    p_genfb(1, &fb_a); p_genfb(1, &fb_b);
    if (g) SDL_GL_SetSwapInterval(1);   /* 2 khung hien lien nhau phai cach nhau 1 nhip man hinh */
    t0 = now_s();
}

static void report(void)
{
    double t = now_s(), d = t - t0;
    if (d < 10) return;
    say("[lsfg-dem] %.1f s: khung that %llu (%.1f fps), LSFG hien %llu, bo qua %llu, nhip 60 %llu -> hien thi %.1f fps | cho swap %.1f ms/khung, GL loi 0x%x",
        d, (unsigned long long)n_real, n_real / d, (unsigned long long)n_gen, (unsigned long long)n_skip, (unsigned long long)n_low,
        (n_real + n_gen) / d, wait_s * 1000 / (n_real ? n_real : 1), p_err ? p_err() : 0);
    { char b[400] = ""; lsw_nhip_bao(b, sizeof b); say("   %s", b); }
    n_real = n_gen = n_skip = n_low = 0; wait_s = 0; t0 = t;
}

static void swap(SDL_Window* win) { double a = now_s(); SDL_GL_SwapWindow(win); wait_s += now_s() - a; }
static void tex_fb(U target, U fb, U tex) { p_bindfb(target, fb); p_fbtex(target, COL0, TEX2D, tex, 0); }

void sh12_swap(SDL_Window* win, int w, int h, int want)
{
    int gen = 0;
    double t;
    if (!state && w > 0 && h > 0) start(w, h);
    n_real++;
    t = now_s();
    if (last_real > 0 && t - last_real < 0.25) ema = ema > 0 ? ema * 0.9 + (t - last_real) * 0.1 : t - last_real;
    last_real = t;
    if (state == 1 && !want) { n_low++; if (was_on) { lsw_gl_reset(g); lsw_schedule(t, false, true); was_on = 0; } }
    if (state == 1 && want) {
        LswPlan p = lsw_schedule(t, true, true);
        was_on = 1;
        if (p.reset_history) lsw_gl_reset(g);
        if (p.passthrough || !p.update_history) n_skip++;
        else {
            save();
            p_dis(SCIS);
            if (!real_tex || rw != w || rh != h) {
                if (real_tex) p_deltex(1, &real_tex);
                p_active(TEX0);
                p_gentex(1, &real_tex); p_bindtex(TEX2D, real_tex); p_storage(TEX2D, 1, 0x8058 /* RGBA8 */, w, h);
                rw = w; rh = h;
            }
            p_bindfb(RFB, 0); tex_fb(DFB, fb_a, real_tex);
            p_blit(0, 0, w, h, 0, 0, w, h, CBIT, NEAR_);                                       /* giu khung that */
            p_bindfb(RFB, fb_a); tex_fb(DFB, fb_b, lsw_gl_input_texture(g));
            p_blit(0, 0, w, h, 0, 0, lsw_gl_width(g), lsw_gl_height(g), CBIT, LIN);
            lsw_nhip_tinh(&p);
            lsw_gl_timestamps(g, p.timestamps, p.count);
            lsw_gl_run(g);
            if (lsw_gl_ready(g) && p.count > 0) {
                tex_fb(RFB, fb_b, lsw_gl_generated_texture(g, 0)); p_bindfb(DFB, 0);
                p_blit(0, 0, lsw_gl_width(g), lsw_gl_height(g), 0, 0, w, h, CBIT, LIN);
                lsw_nhip_nhan(1, 0);
                swap(win);                                                                     /* khung sinh */
                tex_fb(RFB, fb_a, real_tex); p_bindfb(DFB, 0);
                p_blit(0, 0, w, h, 0, 0, w, h, CBIT, NEAR_);
                gen = 1;
            }
            restore();
        }
    }
    lsw_nhip_nhan(0, 0);
    swap(win);                                                                                 /* khung that */
    if (gen) { n_gen++; __atomic_add_fetch(&extra, 1, __ATOMIC_RELAXED); }
    cf_overlay_beat(w, h);
    report();
}
