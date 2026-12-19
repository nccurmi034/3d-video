sc.render.fps = FPS
if QUALITY == 'preview':
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 20; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
    sc.render.resolution_percentage = 50
else:
    sc.render.engine = 'BLENDER_EEVEE'
    ev = sc.eevee
    for a_, v_ in (('taa_render_samples', 32), ('use_raytracing', True), ('ray_tracing_method', 'SCREEN'), ('use_fast_gi', True),
                   ('fast_gi_resolution', '2'), ('use_shadows', True), ('shadow_ray_count', 2), ('shadow_step_count', 6)):
        try: setattr(ev, a_, v_)
        except Exception as e: print('eevee', a_, e)
    try: ev.ray_tracing_options.resolution_scale = '4'; ev.ray_tracing_options.use_denoise = True
    except Exception as e: print('rt opts', e)
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .22
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.render.resolution_percentage = 100
vs = sc.view_settings
for t in ('AgX', 'Filmic', 'Standard'):
    try: vs.view_transform = t; break
    except Exception: pass
for lk in ('Medium High Contrast', 'AgX - Medium High Contrast', 'Filmic - Medium High Contrast'):
    try: vs.look = lk; break
    except Exception: pass
try: sc.render.image_settings.media_type = 'VIDEO'
except Exception as e: print("media_type", e)
try:
    sc.render.image_settings.file_format = 'FFMPEG'
    sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'
    sc.render.ffmpeg.constant_rate_factor = 'PERC_LOSSLESS'; sc.render.ffmpeg.ffmpeg_preset = 'GOOD'
except Exception as e: print("ffmpeg setup", e)

# v6b: tame fireflies / green blotches from very bright neon on Eevee ray tracing
try:
    sc.eevee.clamp_surface_indirect = 4.0
    sc.eevee.gi_glossy_clamp = 8.0
    sc.eevee.ray_tracing_options.denoise_temporal = False
except Exception as e: print('clamp', e)

# v6c: night look - AgX washes neon/sky to white, use Standard + slightly lower exposure
try:
    sc.view_settings.view_transform = 'Standard'
    try: sc.view_settings.look = 'None'
    except Exception: pass
    sc.view_settings.exposure = -0.4
except Exception as e: print('view', e)

# v6d: Ray tracing produced green/red blotches on the user's Intel GPU -> use light probes instead
try:
    sc.eevee.use_raytracing = False
except Exception as e: print('rt', e)

# v8: Cycles final (cloud render) -- reflections, volumetrics, DOF
try:
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
    sc.cycles.volume_bounces = 0; sc.cycles.max_bounces = 6; sc.cycles.glossy_bounces = 4; sc.cycles.transmission_bounces = 4
    sc.cycles.volume_step_rate = 1.5; sc.cycles.volume_max_steps = 160
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.render.motion_blur_shutter = .5
except Exception as e: print('cycles cfg', e)
