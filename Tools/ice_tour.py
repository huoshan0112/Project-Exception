"""Encode the 24 fps IceRoom tour with the project's Blender 4.5 LTS."""
import bpy
import sys
from pathlib import Path

folder, movie = [Path(arg).resolve() for arg in sys.argv[sys.argv.index('--')+1:]]
frames=[folder/('%04d.jpg'%i) for i in range(648)]
if not all(path.is_file() and path.stat().st_size>0 for path in frames):
    raise ValueError('Need the complete ICE_TOUR_OK sequence')
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.resolution_x=1280
scene.render.resolution_y=720
scene.render.resolution_percentage=100
scene.render.fps=24
scene.render.fps_base=1
scene.frame_start=1
scene.frame_end=len(frames)
scene.view_settings.view_transform='Standard'
scene.sequencer_colorspace_settings.name='sRGB'
editor=scene.sequence_editor_create()
strip=editor.strips.new_image('Unity walk',str(frames[0]),1,1)
for path in frames[1:]:
    strip.elements.append(path.name)
strip.frame_final_duration=len(frames)
scene.render.use_sequencer=True
scene.render.image_settings.file_format='FFMPEG'
scene.render.ffmpeg.format='MPEG4'
scene.render.ffmpeg.codec='H264'
scene.render.ffmpeg.audio_codec='NONE'
scene.render.ffmpeg.constant_rate_factor='HIGH'
scene.render.ffmpeg.ffmpeg_preset='GOOD'
scene.render.filepath=str(movie)
bpy.ops.render.render(animation=True)
if not movie.is_file() or movie.stat().st_size<100000:
    raise RuntimeError('Movie missing or unexpectedly small')
print('ICE_MOVIE_OK',len(frames),movie.stat().st_size)
