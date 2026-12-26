from edit import *
def run(*args):
 subprocess.run([ff,'-v','error','-y',*args],check=True)
# The last shot starts on an IDR at exactly 76 seconds.
run('-i','master.mp4','-map','0:v','-c','copy','-frames:v','2280','body.mp4')
cmd=[ff,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-video_size','1080x1920','-framerate','30','-i','pipe:0','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','7','-preset','fast','-crf','16','-maxrate','24M','-bufsize','48M','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','tail.mp4']
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for n in range(2280,2400):proc.stdin.write(image(n).tobytes())
proc.stdin.close()
assert not proc.wait()
Path('parts.txt').write_text("file 'body.mp4'\nduration 76.0\nfile 'tail.mp4'\n")
run('-f','concat','-i','parts.txt','-c:v','copy','-metadata','title=大悟一中｜树荫下的校园漫游 · V18','picture.mp4')
