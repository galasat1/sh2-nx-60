"""va_lsfg_sh12.py sh1|sh2 : ghep LSFG (lsfg_sh12.c) vao cay build. Chay lai duoc.
sh1: ~/sh1_vi (sau va_fps_sh1.py) | sh2: ~/sh2_fps/src (sau va_sh2.py)"""
import sys, os, shutil
H = os.path.dirname(os.path.abspath(__file__)); LSW = '/mnt/c/port/tools/lsfg/lsfg_switch'
def sua(path, pairs):
    t = open(path, encoding='utf-8').read()
    for a, b in pairs:
        if b in t: print('da co', os.path.basename(path), a[:40].strip()); continue
        assert t.count(a) == 1, f'{path}: {t.count(a)} lan {a[:80]!r}'
        t = t.replace(a, b)
    open(path, 'w', encoding='utf-8', newline='').write(t); print('va', path)
SUB = f'''set(LSFG_SWITCH_DEKO3D OFF CACHE BOOL "" FORCE)
  set(LSFG_SWITCH_VULKAN OFF CACHE BOOL "" FORCE)
  set(LSFG_SWITCH_GL ON CACHE BOOL "" FORCE)
  add_subdirectory("{LSW}" lsfg_switch)
'''
def lib(ini, log, port): return f'''  add_library(sh12lsfg STATIC "${{CMAKE_SOURCE_DIR}}/src/lsfg/lsfg_sh12.c")
  target_include_directories(sh12lsfg PRIVATE "{LSW}/include" ${{DEVKITPRO}}/portlibs/switch/include /opt/devkitpro/portlibs/switch/include)
  target_compile_definitions(sh12lsfg PRIVATE LSFG_SWITCH_GL=1 LSFG_INI1="{ini}" LSFG_LOG="{log}" LSFG_PORT="{port}")
  target_link_libraries(sh12lsfg PUBLIC lsfg_switch)
'''
g = sys.argv[1]
if g == 'sh2':
    R = os.path.expanduser('~/sh2_fps/src'); os.makedirs(R + '/src/lsfg', exist_ok=True); shutil.copy(H + '/lsfg_sh12.c', R + '/src/lsfg/')
    sua(R + '/src/d3d8/d3d8.c', [
     ('void cf_overlay_beat(uint32_t w, uint32_t h);  /* src/switch: FPS cho Status Monitor */\n', 'void sh12_swap(SDL_Window *win, int w, int h, int want);  /* src/lsfg: LSFG x2 + FPS cho Status Monitor */\n'),
     ('    SDL_GL_SwapWindow(rt_window);\n#ifdef __SWITCH__\n    cf_overlay_beat(bb->tw, bb->th);\n#endif\n', '#ifdef __SWITCH__\n    sh12_swap(rt_window, ww, wh, 1);\n#else\n    SDL_GL_SwapWindow(rt_window);\n#endif\n')])
    sua(R + '/CMakeLists.txt', [('  nx_generate_nacp(sh2.nacp', '  # LSFG (Me 22/12/2026)\n  ' + SUB + lib('sdmc:/switch/sh2-nx/lsfg.ini', 'sdmc:/switch/sh2-nx/sh2-lsfg.log', 'sdmc:/switch/sh2-nx')
      + '  target_link_libraries(sh2 PRIVATE sh12lsfg EGL glapi drm_nouveau stdc++)\n  nx_generate_nacp(sh2.nacp')])
else:
    P = os.path.expanduser('~/sh1_vi/pc_port'); os.makedirs(P + '/lsfg_nx', exist_ok=True); shutil.copy(H + '/lsfg_sh12.c', P + '/lsfg_nx/')  # ngoai src/ vi CMake GLOB src
    X = P + '/PsyCross/src/render/PsyX_render.cpp'
    KH = 'extern "C" void sh12_swap(SDL_Window* win, int w, int h, int want); /* src/lsfg */\n'
    sua(X, [
     ('extern "C" void cf_overlay_beat(unsigned int w, unsigned int h); /* src/overlay: FPS cho Status Monitor */\n', KH + 'extern "C" int g_ShLsfgWant; int g_ShLsfgWant = 0; /* game_main.c: 1 = dang choi o nhip 30 */\n'),
     ('''	SDL_GL_SwapWindow(g_window);
#endif

#if defined(__SWITCH__)
	{ int bw = 0, bh = 0; PsyX_GetScreenSize(&bw, &bh); cf_overlay_beat((unsigned)bw, (unsigned)bh); }
#endif
''', '''#if defined(__SWITCH__)
	sh12_swap(g_window, g_windowWidth, g_windowHeight, g_ShLsfgWant);
#else
	SDL_GL_SwapWindow(g_window);
#endif
#endif
'''),
     # LSFG can compute shader -> context GL 4.3 core (Mesa van nhan shader "#version 300 es"); hong thi ve GLES 3 nhu cu
     ('''	if(!SDL_GL_CreateContext(g_window))
	{
		eprinterr("Failed to initialise - OpenGL ES''', '''	SDL_GLContext nxctx = NULL;
#if defined(__SWITCH__)
	SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, 4);
	SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION, 3);
	SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, SDL_GL_CONTEXT_PROFILE_CORE);
	nxctx = SDL_GL_CreateContext(g_window);
	if (!nxctx)
	{
		SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, OGLES_VERSION);
		SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION, 0);
		SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, SDL_GL_CONTEXT_PROFILE_ES);
	}
#endif
	if(!nxctx && !SDL_GL_CreateContext(g_window))
	{
		eprinterr("Failed to initialise - OpenGL ES'''),
     ('''	SDL_GL_SetAttribute(SDL_GL_STENCIL_SIZE, 1);
''', '''	SDL_GL_SetAttribute(SDL_GL_STENCIL_SIZE, 1);
#if defined(__SWITCH__)
	SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, 4); /* LSFG: chon EGL config cho GL desktop */
	SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION, 3);
	SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, SDL_GL_CONTEXT_PROFILE_CORE);
#endif
''')])
    # GL core bo GL_LUMINANCE_ALPHA -> VRAM dung RG8 (shader tu doi .ra -> .rg)
    sua(P + '/PsyCross/include/PsyX/PsyX_render.h', [('#elif defined(RENDERER_OGLES)\n#\tdefine VRAM_FORMAT            GL_LUMINANCE_ALPHA\n',
      '#elif defined(RENDERER_OGLES) && defined(__SWITCH__)\n#\tdefine VRAM_FORMAT            GL_RG\n#\tdefine VRAM_INTERNAL_FORMAT   GL_RG8\n#elif defined(RENDERER_OGLES)\n#\tdefine VRAM_FORMAT            GL_LUMINANCE_ALPHA\n')])
    sua(P + '/src/fmv/fmv_player.cpp', [
     ('extern "C" void cf_overlay_beat(unsigned int w, unsigned int h); /* src/overlay: FPS cho Status Monitor */\n', KH),
     ('''    SDL_GL_SwapWindow(g_window);
#if defined(__SWITCH__)
    cf_overlay_beat((unsigned)windowWidth, (unsigned)windowHeight);
#endif
''', '''#if defined(__SWITCH__)
    sh12_swap(g_window, windowWidth, windowHeight, 2);
#else
    SDL_GL_SwapWindow(g_window);
#endif
''')])
    sua(os.path.expanduser('~/sh1_vi/src/bodyprog/sys/game_main.c'), [
     ('''                ML_TRACE("VSync-nonGameplay");
''', '''                ML_TRACE("VSync-nonGameplay");
#if defined(SH_PC_PORT) && defined(__SWITCH__)
                { extern int g_ShLsfgWant; g_ShLsfgWant = 0; }
#endif
'''),
     ('''                    if (effectiveMin > 0 || s_lastFrameTime == 0)
''', '''#if defined(__SWITCH__)
                    { extern int g_ShLsfgWant; g_ShLsfgWant = effectiveMin >= 2; }
#endif
                    if (effectiveMin > 0 || s_lastFrameTime == 0)
''')])
    sua(P + '/CMakeLists.txt', [('''if(SH_SWITCH)
    # SDL2 and OpenAL: linked directly here''', '''if(SH_SWITCH)
  # LSFG (Me 22/12/2026)
  ''' + SUB + lib('sdmc:/config/lsfg/sh1.ini', 'sdmc:/config/lsfg/sh1-lsfg.log', 'sdmc:/config/lsfg').replace('/src/lsfg/', '/lsfg_nx/')
     + '''  target_link_libraries(${EXECUTABLE_NAME} PRIVATE sh12lsfg)
    # SDL2 and OpenAL: linked directly here''')])
print('XONG')
